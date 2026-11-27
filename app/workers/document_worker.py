import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Thêm thư mục gốc của dự án vào sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Nạp file .env cho Celery Worker
load_dotenv(ROOT_DIR / ".env")

# Vô hiệu hóa Xet và HF Transfer để đảm bảo tải mô hình ổn định
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"

import requests
from celery import Celery
from celery.utils.log import get_task_logger

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery("legal_document_tasks", broker=REDIS_URL, backend=REDIS_URL)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    result_extended=True,
    task_store_errors_even_if_ignored=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=50,
    # queue cho doc
    task_default_queue="doc_ingestion"
)

logger = get_task_logger(__name__)
_pipeline = None

def get_pipeline():
    global _pipeline
    if _pipeline is None:
        from app.ingestion_pipeline import DocumentIngestionPipeline
        _pipeline = DocumentIngestionPipeline()
    return _pipeline

# Bắn kết quả về webhook client 
def send_webhook_notification(webhook_url: str, payload: dict):
    try:
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        logger.info(f"[DOCS QUEUE]Webhook gửi tới {webhook_url} thành công ({response.status_code})")
    except Exception as e:
        logger.error(f"[DOCS QUEUE]Không thể gửi Webhook tới {webhook_url}: {str(e)}")


@celery_app.task(bind=True, name="process_legal_document_task")
def process_legal_document_task(self, file_path: str, webhook_url: str = None) -> dict:
    task_id = self.request.id
    logger.info(f"[DOCS QUEUE]Worker nhận xử lý file: {file_path} (Task ID: {task_id})")

    # Kiểm tra an toàn: nếu tệp không tồn tại (do tác vụ trùng lặp hoặc redelivery của Celery)
    if not os.path.exists(file_path):
        logger.warning(f"File tạm '{file_path}' không tồn tại. Tác vụ có thể đã hoàn tất hoặc bị gửi lặp, bỏ qua an toàn.")
        return {
            "status": "already_processed",
            "file_name": os.path.basename(file_path),
            "message": "Tệp đã được xử lý xong trước đó hoặc không tìm thấy trên hệ thống đệm."
        }

    task_logs = []

    def log_progress(msg: str, step: str = "PROCESSING", percent: int = 0):
        from datetime import datetime
        log_line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        task_logs.append(log_line)
        logger.info(f"[{task_id}] {msg}")
        self.update_state(
            state="PROCESSING",
            meta={
                "logs": task_logs,
                "step": step,
                "percent": percent,
                "message": msg
            }
        )

    log_progress(f"Bắt đầu tiếp nhận tác vụ xử lý: {os.path.basename(file_path)}", "STARTING", 5)

    try:
        pipeline = get_pipeline()
        result = pipeline.process_uploaded_file(file_path, progress_callback=log_progress)

        # Dọn dẹp file tạm
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass

        # Bổ sung danh sách log vào kết quả cuối
        if isinstance(result, dict):
            result["logs"] = task_logs

        # Chuẩn bị payload thông báo
        webhook_payload = {
            "event": "document.processed",
            "task_id": task_id,
            "status": result.get("status") if isinstance(result, dict) else "success",
            "data": result
        }

        # Nếu client có truyền webhook_url tự động bắn kết quả về
        if webhook_url:
            send_webhook_notification(webhook_url, webhook_payload)

        return result

    except Exception as e:
        logger.error(f"Lỗi xử lý Task {task_id}: {str(e)}")
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass

        error_payload = {
            "event": "document.failed",
            "task_id": task_id,
            "status": "error",
            "error": str(e),
            "logs": task_logs
        }

        if webhook_url:
            send_webhook_notification(webhook_url, error_payload)

        raise e
