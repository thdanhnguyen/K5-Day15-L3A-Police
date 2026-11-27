import os
import torch
import re
import json
import random
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
from sklearn.model_selection import train_test_split
from collections import defaultdict

# Thư viện đọc file
import pymupdf  # PyMuPDF
import docx
import numpy as np
from PIL import Image
import ssl
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except Exception:
    pass

LOCAL_VIETOCR_WEIGHTS = Path("app/models/vietocr/vgg_transformer.pth")
_vietocr_engine = None
_det_engine = None

def get_ocr_engines():
    global _vietocr_engine, _det_engine
    if _vietocr_engine is None or _det_engine is None:
        try:
            from vietocr.tool.predictor import Predictor
            from vietocr.tool.config import Cfg
            from paddleocr import PaddleOCR

            if _vietocr_engine is None:
                config = Cfg.load_config_from_name('vgg_transformer')
                config['device'] = 'cuda:0' if torch.cuda.is_available() else 'cpu'
                print(f"[LAZY LOAD] VietOCR khởi tạo trên thiết bị: {config['device']}")
                config['predictor']['beamsearch'] = False

                if LOCAL_VIETOCR_WEIGHTS.exists() and LOCAL_VIETOCR_WEIGHTS.stat().st_size > 10 * 1024 * 1024:
                    config['weights'] = str(LOCAL_VIETOCR_WEIGHTS.resolve())
                    print(f"[LAZY LOAD] VietOCR nạp trọng số local: {config['weights']}")
                else:
                    config['weights'] = 'https://drive.google.com/uc?id=13327Y1tz1ohsm5YZMyXVMPIOjoOA0OaA'
                    print("[LAZY LOAD] VietOCR trỏ link trọng số qua Google Drive thay vì vocr.vn...")
                _vietocr_engine = Predictor(config)

            if _det_engine is None:
                print("[LAZY LOAD] PaddleOCR Detector khởi tạo...")
                _det_engine = PaddleOCR(use_angle_cls=True, lang='en', det=True, rec=False, show_log=False)
        except Exception as ocr_err:
            print(f"[OCR WARNING] Không thể khởi tạo VietOCR / PaddleOCR: {ocr_err}")
            return None, None
    return _det_engine, _vietocr_engine

# Bảng mapping nhãn (0 -> 11 tương ứng LegalRank 1 -> 12)
RANK_TO_LABEL = {
    1: 0,   # Hiến pháp
    2: 1,   # Luật, Bộ luật, Nghị quyết Quốc hội
    3: 2,   # Pháp lệnh, Nghị quyết UBTVQH
    4: 3,   # Lệnh, Quyết định Chủ tịch nước
    5: 4,   # Nghị định, Nghị quyết Chính phủ
    6: 5,   # Quyết định Thủ tướng
    7: 6,   # Nghị quyết Hội đồng Thẩm phán TANDTC
    8: 7,   # Thông tư Bộ ngành, Chánh án, VKSNDTC, Tổng KTNN
    9: 8,   # Thông tư liên tịch
    10: 9,  # Nghị quyết HĐND cấp tỉnh
    11: 10, # Quyết định UBND cấp tỉnh
    12: 11,  # VBQPPL đơn vị HC-KT đặc biệt
    99: 12  # Khác / Ngoài 12 cấp VBQPPL
}

# Module đọc nội dung text sạch từ đa định dạng file
class UniversalFileExtractor:
    
    @staticmethod
    def extract_text(file_path: str, max_pages: Optional[int] = None) -> str:
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".txt":
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            except UnicodeDecodeError:
                with open(file_path, "r", encoding="latin-1") as f:
                    return f.read()

        elif ext == ".docx":
            doc = docx.Document(file_path)
            lines = []
            for p in doc.paragraphs:
                if p.text.strip():
                    lines.append(p.text.strip())
            # Đọc thêm cả bảng biểu nếu có
            for table in doc.tables:
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_data:
                        lines.append(" | ".join(row_data))
            return "\n".join(lines)

        elif ext == ".pdf":
            doc = pymupdf.open(file_path)
            lines = []
            file_name = os.path.basename(file_path)
            
            # Nếu max_pages là None, quét toàn bộ trang trong văn bản
            total_pages = len(doc)
            num_pages_to_scan = min(max_pages, total_pages) if max_pages is not None else total_pages
            for page_idx in range(num_pages_to_scan):
                page = doc[page_idx]
                
                # Ưu tiên bóc tách text kỹ thuật số trực tiếp
                text = page.get_text("text").strip()
                
                if len(text) > 30:
                    lines.append(text)
                else:
                    # Xử lý file PDF Scan bằng Paddle Det + VietOCR
                    try:
                        pix = page.get_pixmap(dpi=200)
                        img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
                        if pix.n == 4:
                            img_np = img_np[:, :, :3]
                            
                        pil_img = Image.fromarray(img_np)
                        det_engine_instance, vietocr_engine_instance = get_ocr_engines()
                        if det_engine_instance is None or vietocr_engine_instance is None:
                            continue
                        det_res = det_engine_instance.text_detector(img_np)
                        boxes = det_res[0] if isinstance(det_res, (tuple, list)) else det_res
                        
                        # Chuyển đổi an toàn sang danh sách tọa độ (xmin, ymin, xmax, ymax) kiểu số nguyên (int)
                        crop_boxes = []
                        if boxes is not None and len(boxes) > 0:
                            for box in boxes:
                                box_arr = np.array(box)
                                if box_arr.ndim != 2:
                                    continue
                                
                                # Ép về số nguyên Python int
                                xmin = max(0, int(np.min(box_arr[:, 0])))
                                xmax = int(np.max(box_arr[:, 0]))
                                ymin = max(0, int(np.min(box_arr[:, 1])))
                                ymax = int(np.max(box_arr[:, 1]))
                                
                                if (xmax - xmin >= 5) and (ymax - ymin >= 5):
                                    crop_boxes.append((int(ymin), int(xmin), int(xmax), int(ymax)))

                        # Sắp xếp tọa độ từ trên xuống dưới
                        crop_boxes.sort(key=lambda b: (b[0], b[1]))
                        
                        # Cắt ảnh và nhận diện dấu chuẩn bằng VietOCR
                        for ymin, xmin, xmax, ymax in crop_boxes:
                            crop_line = pil_img.crop((xmin, ymin, xmax, ymax))
                            text_line = vietocr_engine_instance.predict(crop_line).strip()
                            if text_line:
                                lines.append(text_line)
                                
                    except Exception as e:
                        print(f"Lỗi {file_name}: {e}")
                        if text:
                            lines.append(text)
                            
            doc.close()
            return "\n".join(lines)

        elif ext == ".json":
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data.get("content", "") or data.get("text", "") or json.dumps(data, ensure_ascii=False)
                return str(data)

        else:
            raise ValueError(f"Định dạng {ext} không được hỗ trợ!")


# Trích xuất 25-35 dòng đầu phần Header chứa Metadata để gán nhãn PhoBERT
class DocumentHeaderParser:

    @staticmethod
    def get_header_text(raw_text: str, max_lines: int = 35, max_chars: int = 1500) -> str:
        lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
        header_lines = lines[:max_lines]
        header_text = "\n".join(header_lines)
        return header_text[:max_chars].strip()

    @staticmethod
    def auto_guess_rank(header_text: str) -> Optional[int]:
        """Tự động suy luận LegalRank 1-12 từ nội dung text nếu không có nhãn thư mục"""
        text_upper = header_text.upper()

        if "HIẾN PHÁP" in text_upper:
            return 1
        if "THÔNG TƯ LIÊN TỊCH" in text_upper or "TTLT" in text_upper:
            return 9
        if "BỘ LUẬT" in text_upper or "LUẬT SỐ" in text_upper or "/QH" in text_upper:
            return 2
        if "PHÁP LỆNH" in text_upper or "/UBTVQH" in text_upper:
            return 3
        if "L-CTN" in text_upper or "QĐ-CTN" in text_upper or ("CHỦ TỊCH NƯỚC" in text_upper and "QUYẾT ĐỊNH" in text_upper):
            return 4
        if "NĐ-CP" in text_upper or "NGHỊ ĐỊNH" in text_upper or ("NGHỊ QUYẾT" in text_upper and "CHÍNH PHỦ" in text_upper):
            return 5
        if "QĐ-TTG" in text_upper or "THỦ TƯỚNG CHÍNH PHỦ" in text_upper:
            return 6
        if "NQ-HĐTP" in text_upper or "HỘI ĐỒNG THẨM PHÁN" in text_upper:
            return 7
        if "THÔNG TƯ" in text_upper or "/TT-" in text_upper or "/TT/" in text_upper:
            return 8
        if "NQ-HĐND" in text_upper or ("NGHỊ QUYẾT" in text_upper and "HỘI ĐỒNG NHÂN DÂN" in text_upper):
            return 10
        if "QĐ-UBND" in text_upper or ("QUYẾT ĐỊNH" in text_upper and "ỦY BAN NHÂN DÂN" in text_upper):
            return 11
        if "ĐẶC KHU" in text_upper or "ĐƠN VỊ HÀNH CHÍNH - KINH TẾ ĐẶC BIỆT" in text_upper:
            return 12

        return 99

# Quét thư mục, trích xuất Header và xuất train, val
def process_raw_directory(
    raw_dir: str = "finetune/raw_documents",
    output_dir: str = "finetune/data",
    train_ratio: float = 0.85
):
   
    raw_path = Path(raw_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    supported_exts = {".pdf", ".docx", ".txt", ".json"}
    all_samples: List[Dict[str, Any]] = []
    skipped_files = []

    print(f"Bắt đầu quét thư mục: {raw_dir}")

    file_count = 0
    for file_path in raw_path.rglob("*"):
        if file_path.suffix.lower() not in supported_exts:
            continue

        file_count += 1
        print(f"[{file_count}] Đang xử lý: {file_path.name} ...")

        try:
            # Đọc nội dung thô
            raw_text = UniversalFileExtractor.extract_text(str(file_path), max_pages=2)
            if not raw_text.strip():
                skipped_files.append((file_path.name, "File rỗng"))
                continue

            # Lấy phần Header mở đầu
            header_text = DocumentHeaderParser.get_header_text(raw_text)

            # Xác định nhãn, ưu tiên kiểm tra xem file có nằm trong thư mục rank_X hay không
            assigned_rank = None
            for parent in file_path.parents:
                parent_name = parent.name.lower()
                if "rank_khac" in parent_name or "khac" in parent_name:
                    assigned_rank = 99
                    break
                match = re.search(r'rank_(\d+)', parent_name)
                if match:
                    assigned_rank = int(match.group(1))
                    break

            # Nếu không có thư mục rank_X, dùng Regex tự đoán
            if assigned_rank is None or assigned_rank not in RANK_TO_LABEL:
                assigned_rank = DocumentHeaderParser.auto_guess_rank(header_text)

            if assigned_rank is None or assigned_rank not in RANK_TO_LABEL:
                skipped_files.append((file_path.name, "Không tự nhận diện được loại văn bản"))
                continue

            label_id = RANK_TO_LABEL[assigned_rank]

            all_samples.append({
                "text": header_text,
                "label": label_id,
                "metadata": {
                    "file_name": file_path.name,
                    "legal_rank": assigned_rank
                }
            })

        except Exception as e:
            skipped_files.append((file_path.name, f"Lỗi đọc file: {str(e)}"))

    print(f"Tổng số văn bản bóc tách thành công: {len(all_samples)}")
    if skipped_files:
        print(f"Bỏ qua {len(skipped_files)} file:")
        for name, reason in skipped_files[:5]:
            print(f"    - {name}: {reason}")
        if len(skipped_files) > 5:
            print(f"    ... và {len(skipped_files) - 5} file khác.")

    if not all_samples:
        print("Không có mẫu dữ liệu nào để xuất. Vui lòng kiểm tra lại thư mục đầu vào.")
        return

     # Gom nhóm các mẫu theo nhãn 
    samples_by_label = defaultdict(list)
    for sample in all_samples:
        samples_by_label[sample["label"]].append(sample)

    train_data = []
    val_data = []

    # Chia train/val cho từng class
    for label_id, class_samples in samples_by_label.items():
        n_samples = len(class_samples)
        
        # Tính số lượng val ít nhất 1 file, nhiều nhất 10%
        n_val = max(1, round(n_samples * 0.1))
        
        # Nếu class chỉ có đúng 1 file, bắt buộc cho vào val để đủ điều kiện của bạn
        if n_samples <= 1:
            val_data.extend(class_samples)
            continue
            
        # Chia dữ liệu của class này
        c_train, c_val = train_test_split(
            class_samples,
            test_size=n_val,
            random_state=42
        )
        train_data.extend(c_train)
        val_data.extend(c_val)

    # Ghi file JSONL
    train_file = out_path / "train.jsonl"
    val_file = out_path / "val.jsonl"

    with open(train_file, "w", encoding="utf-8") as f:
        for item in train_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    with open(val_file, "w", encoding="utf-8") as f:
        for item in val_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"Xuất file thành công:")
    print(f"    - Train JSONL ({len(train_data)} mẫu): {train_file}")
    print(f"    - Val JSONL   ({len(val_data)} mẫu): {val_file}")


if __name__ == "__main__":
    process_raw_directory(
        raw_dir="data/raw_documents",
        output_dir="finetune/data",
        train_ratio=0.9
    )