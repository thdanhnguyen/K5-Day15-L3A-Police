from dotenv import load_dotenv
load_dotenv()
import os
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
import uuid
import shutil
from typing import Optional
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from celery.result import AsyncResult

from app.workers.document_worker import celery_app, process_legal_document_task
from app.workers.query_worker import celery_query_app, process_legal_query_task
from app.schemas.chat_schema import ChatRequest

app = FastAPI(title="DMT Legal GraphRAG API", version="1.0.0")

STATIC_DIR = Path("app/static")
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

class TranslationRequest(BaseModel):
    text: str
    source_lang: str = "vi"
    target_lang: str = "en"

TEMP_UPLOAD_DIR = Path("data/temp_uploads")
TEMP_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
INDEX_HTML_PATH = Path("app/templates/index.html")

@app.on_event("startup")
async def startup_event():
    """Tự động kiểm tra và phục hồi dữ liệu đồ thị nếu container NebulaGraph bị rỗng"""
    import threading
    from app.services.graph_sync_service import auto_sync_nebulagraph_from_es
    # Chạy trong luồng phụ để không làm chậm thời gian khởi động của API
    threading.Thread(target=auto_sync_nebulagraph_from_es, daemon=True).start()

@app.get("/", response_class=HTMLResponse)
async def serve_demo_ui():
    """Phục vụ giao diện Demo trực tiếp tại root URL"""
    if INDEX_HTML_PATH.exists():
        return HTMLResponse(content=INDEX_HTML_PATH.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>DMT Legal GraphRAG API</h1><p>Demo UI chưa được tạo.</p>")


@app.post("/api/v1/documents/upload", status_code=202)
async def upload_document_endpoint(
    file: UploadFile = File(...),
    webhook_url: Optional[str] = Form(None)  # Nhận Webhook URL từ Client
):
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in [".pdf", ".docx", ".txt", ".json"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Định dạng file '{file_ext}' không được hỗ trợ."
        )

    unique_filename = f"{uuid.uuid4().hex}_{file.filename}"
    saved_file_path = TEMP_UPLOAD_DIR / unique_filename

    try:
        with open(saved_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Không thể lưu file đệm: {str(e)}")

    # Đẩy task vào Redis kèm webhook_url
    task = process_legal_document_task.delay(str(saved_file_path), webhook_url)

    return {
        "status": "QUEUED",
        "task_id": task.id,
        "file_name": file.filename,
        "webhook_registered": bool(webhook_url),
        "message": "File đã được tiếp nhận. Kết quả sẽ được cập nhật khi hoàn tất."
    }

@app.post("/api/v1/webhook-test")
async def receive_webhook(payload: dict):
    print("Nhận được kết quả webhook:", payload)
    return {"status": "received"}



# Tiếp nhận câu hỏi từ BE, đẩy vào Redis Queue, trả về Task ID 
@app.post("/api/v1/chat/query", status_code=202)
async def submit_query_endpoint(
    request: ChatRequest,
    webhook_url: Optional[str] = None
):

    task = process_legal_query_task.delay(
        user_query=request.query,
        history=[msg.model_dump() for msg in request.history],
        session_id=request.session_id,
        webhook_url=webhook_url
    )

    return {
        "status": "QUEUED",
        "task_id": task.id,
        "session_id": request.session_id,
        "webhook_registered": bool(webhook_url),
        "message": "Câu hỏi đã được đưa vào hàng đợi xử lý."
    }


# Kiểm tra trạng thái tiến trình câu hỏi dành cho client dùng polling, backup khi webhook ko chạy
@app.get("/api/v1/chat/tasks/{task_id}")
async def get_query_task_status_endpoint(task_id: str):
    task_result = AsyncResult(task_id, app=celery_query_app)
    response = {"task_id": task_id, "state": task_result.state}

    if task_result.state == "PENDING":
        response["message"] = "Đang chờ trong hàng đợi..."
    elif task_result.state in ["PROCESSING", "PROGRESS"]:
        response["message"] = "Đang phân tích, trích xuất và rerank..."
        if isinstance(task_result.info, dict):
            response["meta"] = task_result.info
            response["message"] = task_result.info.get("message", response["message"])
    elif task_result.state == "SUCCESS":
        response["message"] = "Đã xử lý xong."
        response["result"] = task_result.result
    elif task_result.state == "FAILURE":
        response["message"] = "Gặp lỗi xử lý."
        response["error"] = str(task_result.info)

    return response


# Kiểm tra trạng thái tiến trình nạp tài liệu
@app.get("/api/v1/documents/tasks/{task_id}")
async def get_document_task_status_endpoint(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    response = {"task_id": task_id, "state": task_result.state}

    if task_result.state == "PENDING":
        response["message"] = "Đang chờ trong hàng đợi nạp tài liệu..."
    elif task_result.state in ["PROCESSING", "PROGRESS"]:
        response["message"] = "Đang xử lý tài liệu..."
        if isinstance(task_result.info, dict):
            response["meta"] = task_result.info
            response["message"] = task_result.info.get("message", response["message"])
    elif task_result.state == "SUCCESS":
        response["message"] = "Đã xử lý và nạp thành công."
        response["result"] = task_result.result
    elif task_result.state == "FAILURE":
        response["message"] = "Gặp lỗi xử lý tài liệu."
        response["error"] = str(task_result.info)

    return response

# Kiểm tra dữ liệu trực quan trong Elasticsearch và NebulaGraph
@app.get("/api/v1/system/inspection")
async def system_database_inspection_endpoint():
    from app.services.inspection_service import get_full_inspection_data
    return get_full_inspection_data()


# Dịch thuật hai chiều Việt - Anh qua Google Translate API
@app.post("/api/v1/translate")
async def translate_endpoint(req: TranslationRequest):
    from app.services.translator import GoogleTranslator
    try:
        translated_text = GoogleTranslator.translate(
            text=req.text,
            source_lang=req.source_lang,
            target_lang=req.target_lang
        )
        return {
            "status": "success",
            "original": req.text,
            "translated": translated_text,
            "source_lang": req.source_lang,
            "target_lang": req.target_lang
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi dịch thuật: {str(e)}")


# Kiểm thử

class EvaluationRunRequest(BaseModel):
    dataset_path: str = "test/qa_test.json"
    selected_law: Optional[str] = None
    limit_samples: int = 10
    enable_ai_generator: bool = False

@app.get("/api/v1/evaluation/summary")
async def get_evaluation_summary_endpoint(path: Optional[str] = None):
    from app.services.evaluation_service import EvaluationManager
    target_path = path or "test/qa_test.json"
    try:
        available = EvaluationManager.get_available_datasets()
        summary = EvaluationManager.load_dataset_summary(target_path)
        return {
            "status": "success",
            "available_datasets": available,
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/evaluation/run")
async def run_evaluation_endpoint(req: EvaluationRunRequest):
    from app.services.evaluation_service import EvaluationManager
    try:
        manager = EvaluationManager.get_instance()
        task_id = manager.start_batch_evaluation(
            dataset_path=req.dataset_path,
            selected_law=req.selected_law,
            limit_samples=req.limit_samples,
            enable_ai_generator=req.enable_ai_generator
        )
        return {
            "status": "started",
            "task_id": task_id,
            "message": f"Đã bắt đầu kiểm thử {req.limit_samples} mẫu cho: {req.selected_law or 'Tất cả bộ luật'}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/evaluation/tasks/{task_id}")
async def get_evaluation_task_endpoint(task_id: str):
    from app.services.evaluation_service import EvaluationManager
    manager = EvaluationManager.get_instance()
    task = manager.get_task_status(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy tác vụ kiểm thử.")
    return task

@app.post("/api/v1/evaluation/tasks/{task_id}/stop")
async def stop_evaluation_task_endpoint(task_id: str):
    from app.services.evaluation_service import EvaluationManager
    manager = EvaluationManager.get_instance()
    stopped = manager.stop_evaluation(task_id)
    return {"status": "success" if stopped else "not_found", "task_id": task_id}

@app.post("/api/v1/evaluation/upload")
async def upload_evaluation_dataset_endpoint(file: UploadFile = File(...)):
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ tải lên tệp định dạng .json.")
    
    unique_name = f"eval_{uuid.uuid4().hex[:8]}_{file.filename}"
    target_path = TEMP_UPLOAD_DIR / unique_name
    try:
        with open(target_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        from app.services.evaluation_service import EvaluationManager
        summary = EvaluationManager.load_dataset_summary(str(target_path))
        return {
            "status": "success",
            "file_name": file.filename,
            "saved_path": str(target_path),
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi nạp file dataset: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    server_port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=server_port, reload=True)
