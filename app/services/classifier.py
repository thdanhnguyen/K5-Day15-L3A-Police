import os
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

BEST_MODEL_DIR = "finetune/saved_model/best_model"

class DocumentClassifier:
    def __init__(self, model_dir: str = BEST_MODEL_DIR):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print("PhoBert chạy bằng:",self.device)
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=False)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_dir).to(self.device)
        self.model.eval()

    # Dự đoán loại tài liệu
    def classify_header(self, header_text: str) -> dict:

        inputs = self.tokenizer(
            header_text,
            truncation=True,
            max_length=256,
            return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]
            label_id = torch.argmax(probs).item()
            confidence = probs[label_id].item()

        label_name = self.model.config.id2label[label_id]
        
        # Ánh xạ label_id (0-11) sang LegalRank (1-12), label 12 là Rank 99
        rank_mapping = {i: i + 1 for i in range(12)}
        rank_mapping[12] = 99
        legal_rank = rank_mapping.get(label_id, 99)

        return {
            "label_id": label_id,
            "legal_rank": legal_rank,
            "label_name": label_name,
            "confidence": round(confidence, 4),
            "is_valid_vbqppl": legal_rank in range(1, 13)
        }