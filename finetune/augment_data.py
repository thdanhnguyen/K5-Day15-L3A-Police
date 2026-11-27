import json
import random
import re
from pathlib import Path
from collections import defaultdict

TRAIN_INPUT = "finetune/data/train.jsonl"
TRAIN_OUTPUT = "finetune/data/train.jsonl" 
TARGET_SAMPLES_PER_CLASS = 100  # Nhân bản mỗi class lên 100 mẫu 


# Mô phỏng lỗi OCR: rơi rớt dấu, gõ nhầm chữ hoa, thường
def inject_ocr_noise(text: str, noise_prob: float = 0.15) -> str:
    
    lines = text.split('\n')
    noisy_lines = []
    
    for line in lines:
        if random.random() < noise_prob:
            # Ngẫu nhiên viết hoa hoặc thường toàn dòng
            if random.random() < 0.3:
                line = line.upper() if random.random() < 0.5 else line.lower()
            # Ngẫu nhiên thêm khoảng trắng lỗi
            if random.random() < 0.3:
                line = re.sub(r'(\d+)', r' \1 ', line)
        noisy_lines.append(line)
        
    return "\n".join(noisy_lines)


# Thay đổi ngẫu nhiên ngày tháng, năm và số hiệu văn bản
def jitter_metadata(text: str) -> str:
    
    # Thay đổi năm: 2020-2026
    new_year = str(random.randint(2015, 2026))
    text = re.sub(r'năm (20\d{2})', f'năm {new_year}', text)
    text = re.sub(r'/(20\d{2})/', f'/{new_year}/', text)
    
    # Thay đổi số hiệu văn bản: Số 12 -> Số 89
    new_doc_num = str(random.randint(1, 199))
    text = re.sub(r'Số:\s*\d+', f'Số: {new_doc_num}', text)
    text = re.sub(r'Số\s+\d+', f'Số {new_doc_num}', text)
    
    # Thay đổi ngày tháng
    new_day = str(random.randint(1, 28))
    new_month = str(random.randint(1, 12))
    text = re.sub(r'ngày \d+ tháng \d+', f'ngày {new_day} tháng {new_month}', text)
    
    return text


# Bỏ ngẫu nhiên một vài dòng 'Căn cứ' hoặc người ký để tăng tính tổng quát
def drop_random_lines(text: str, drop_prob: float = 0.2) -> str:
    
    lines = text.split('\n')
    if len(lines) <= 5:
        return text
        
    kept_lines = []
    for idx, line in enumerate(lines):
        # Không bỏ 3 dòng tiêu đề đầu tiên
        if idx < 3:
            kept_lines.append(line)
            continue
            
        if line.strip().upper().startswith("CĂN CỨ") and random.random() < drop_prob:
            continue
            
        kept_lines.append(line)
        
    return "\n".join(kept_lines)

# Kết hợp các kĩ thuật tăng cường
def augment_sample(text: str) -> str:
    
    aug_text = jitter_metadata(text)
    aug_text = drop_random_lines(aug_text)
    aug_text = inject_ocr_noise(aug_text)
    return aug_text

def run_augmentation():
    print(f"Đang đọc dữ liệu gốc từ: {TRAIN_INPUT}")
    samples_by_class = defaultdict(list)
    
    with open(TRAIN_INPUT, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            samples_by_class[item["label"]].append(item)
            
    print("\nSỐ LƯỢNG MẪU BAN ĐẦU")
    for label, items in sorted(samples_by_class.items()):
        print(f"Nhãn {label:2d}: {len(items):3d} mẫu")
        
    augmented_data = []
    
    for label, items in samples_by_class.items():
        # Giữ lại mẫu gốc
        augmented_data.extend(items)
        current_count = len(items)
        
        # Nhân bản và biến tấu cho đủ số lượng mục tiêu
        needed = TARGET_SAMPLES_PER_CLASS - current_count
        if needed > 0:
            for _ in range(needed):
                source = random.choice(items)
                new_text = augment_sample(source["text"])
                
                new_item = {
                    "text": new_text,
                    "label": label,
                    "metadata": {
                        "file_name": f"aug_{source['metadata'].get('file_name', 'doc.pdf')}",
                        "legal_rank": source["metadata"].get("legal_rank", 99),
                        "is_augmented": True
                    }
                }
                augmented_data.append(new_item)
                
    # Xáo trộn toàn bộ dữ liệu
    random.seed(42)
    random.shuffle(augmented_data)
    
    # Ghi file mới
    with open(TRAIN_OUTPUT, "w", encoding="utf-8") as f:
        for item in augmented_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
            
    print(f"\nNhân bản hoàn tất! Tổng mẫu sau khi x10: {len(augmented_data)} mẫu")
    print(f"Đã xuất ra file: {TRAIN_OUTPUT}")

if __name__ == "__main__":
    run_augmentation()