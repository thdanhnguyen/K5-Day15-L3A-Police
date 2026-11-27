import os
import json
import torch
import numpy as np
from pathlib import Path
from datasets import Dataset
from sklearn.metrics import accuracy_score, f1_score
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    TrainerCallback,
    DataCollatorWithPadding
)

# Cấu hình Hyperparameters & Thư mục lưu trữ
BASE_MODEL_NAME = "vinai/phobert-base-v2"
CHECKPOINT_DIR = "finetune/checkpoints"
os.makedirs(CHECKPOINT_DIR, exist_ok=True)
model_dir="finetune/saved_model"
os.makedirs(model_dir, exist_ok=True)
BEST_MODEL_DIR = "finetune/saved_model/best_model"
LAST_MODEL_DIR = "finetune/saved_model/last_model"
METRICS_FILE = "finetune/saved_model/best_metrics.json"

MAX_LENGTH = 256
BATCH_SIZE = 16
NUM_EPOCHS = 6
LEARNING_RATE = 1.5e-5  # Hạ nhẹ LR khi train tiếp tục để tránh làm vỡ trọng số cũ

# Định nghĩa bảng ánh xạ 13 nhãn pháp lý
id2label = {
    0: "Rank 1: Hiến pháp",
    1: "Rank 2: Bộ luật, Luật, Nghị quyết Quốc hội",
    2: "Rank 3: Pháp lệnh, Nghị quyết UBTVQH",
    3: "Rank 4: Lệnh, Quyết định Chủ tịch nước",
    4: "Rank 5: Nghị định, Nghị quyết Chính phủ",
    5: "Rank 6: Quyết định Thủ tướng Chính phủ",
    6: "Rank 7: Nghị quyết HĐTP TANDTC",
    7: "Rank 8: Thông tư Bộ ngành, Chánh án, VKSNDTC, Tổng KTNN",
    8: "Rank 9: Thông tư liên tịch",
    9: "Rank 10: Nghị quyết HĐND cấp tỉnh",
    10: "Rank 11: Quyết định UBND cấp tỉnh",
    11: "Rank 12: VBQPPL Đơn vị HC-KT đặc biệt",
    12: "Rank 99: Văn bản khác / Ngoài VBQPPL"
}
label2id = {v: k for k, v in id2label.items()}


# Callback lưu lại trạng thái mô hình ở epoch gần nhất
class SaveLastModelCallback(TrainerCallback):
    
    def __init__(self, output_dir: str, tokenizer):
        self.output_dir = output_dir
        self.tokenizer = tokenizer

    def on_epoch_end(self, args, state, control, model=None, **kwargs):
        if model is not None:
            Path(self.output_dir).mkdir(parents=True, exist_ok=True)
            model.save_pretrained(self.output_dir)
            if self.tokenizer is not None:
                self.tokenizer.save_pretrained(self.output_dir)


def load_jsonl_dataset(file_path: str) -> Dataset:
    texts, labels = [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            item = json.loads(line)
            texts.append(item["text"])
            labels.append(int(item["label"]))
    return Dataset.from_dict({"text": texts, "label": labels})


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    acc = accuracy_score(labels, preds)
    macro_f1 = f1_score(labels, preds, average="macro", zero_division=0)
    return {"accuracy": acc, "f1_macro": macro_f1}


# Đọc điểm Macro-F1 cao nhất từ các lần train trước
def get_historical_best_f1() -> float:
    
    if os.path.exists(METRICS_FILE):
        try:
            with open(METRICS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return float(data.get("best_f1_macro", 0.0))
        except Exception:
            return 0.0
    return 0.0


def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Thiết bị huấn luyện: {device.upper()}")

    # Kiểm tra xem có load tiếp từ Last Model không
    if os.path.exists(os.path.join(LAST_MODEL_DIR, "config.json")):
        model_load_path = LAST_MODEL_DIR
        print(f"Phát hiện mô hình trước đó! Tiếp tục train từ: {LAST_MODEL_DIR}")
    else:
        model_load_path = BASE_MODEL_NAME
        print(f"Chưa có checkpoint cũ. Huấn luyện mới từ gốc: {BASE_MODEL_NAME}")

    tokenizer = AutoTokenizer.from_pretrained(model_load_path, use_fast=False)

    train_dataset = load_jsonl_dataset("finetune/data/train.jsonl")
    val_dataset = load_jsonl_dataset("finetune/data/val.jsonl")

    print(f"Số mẫu Train: {len(train_dataset)} | Số mẫu Val: {len(val_dataset)}")

    def tokenize_fn(examples):
        return tokenizer(examples["text"], truncation=True, max_length=MAX_LENGTH)

    train_tokenized = train_dataset.map(tokenize_fn, batched=True)
    val_tokenized = val_dataset.map(tokenize_fn, batched=True)

    # Load Model
    model = AutoModelForSequenceClassification.from_pretrained(
        model_load_path,
        use_safetensors=True,
        num_labels=len(id2label),
        id2label=id2label,
        label2id=label2id
    )

    # Cấu hình Training
    training_args = TrainingArguments(
        output_dir=CHECKPOINT_DIR,
        learning_rate=LEARNING_RATE,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        num_train_epochs=NUM_EPOCHS,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1_macro",
        greater_is_better=True,
        logging_steps=10,
        save_total_limit=1,
        fp16=torch.cuda.is_available(),
        report_to="none"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_tokenized,
        eval_dataset=val_tokenized,
        processing_class=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer=tokenizer),
        compute_metrics=compute_metrics,
        callbacks=[SaveLastModelCallback(output_dir=LAST_MODEL_DIR, tokenizer=tokenizer)]
    )

    print("Bắt đầu huấn luyện...")
    trainer.train()

    # Đánh giá chất lượng đợt train hiện tại
    print("Đang đánh giá checkpoint tốt nhất của phiên chạy hiện tại...")
    eval_results = trainer.evaluate()
    current_f1 = eval_results.get("eval_f1_macro", 0.0)
    current_acc = eval_results.get("eval_accuracy", 0.0)
    historical_f1 = get_historical_best_f1()

    print(f"KẾT QUẢ ĐỢT TRAIN NÀY : Macro-F1 = {current_f1:.4f} | Accuracy = {current_acc:.4f}")
    print(f"LỊCH SỬ     : Macro-F1 = {historical_f1:.4f}")

    # So sánh và quyết định ghi đè Best Model
    if current_f1 > historical_f1:
        print(f"ĐẠT ĐỈNH MỚI ({current_f1:.4f} > {historical_f1:.4f})! Cập nhật Best Model...")
        Path(BEST_MODEL_DIR).mkdir(parents=True, exist_ok=True)
        trainer.save_model(BEST_MODEL_DIR)
        tokenizer.save_pretrained(BEST_MODEL_DIR)

        # Lưu lại điểm kỷ lục vào file json
        with open(METRICS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "best_f1_macro": current_f1,
                "best_accuracy": current_acc,
                "model_source": model_load_path
            }, f, indent=4, ensure_ascii=False)
        print(f"Đã lưu Best Model mới vào: {BEST_MODEL_DIR}")
    else:
        print(f"Giữ nguyên {BEST_MODEL_DIR} vì cái mới {current_f1:.4f} < {historical_f1:.4f} là cái cũ")

    print(f"Đã cập nhật trạng thái mới nhất vào: {LAST_MODEL_DIR}")


if __name__ == "__main__":
    main()