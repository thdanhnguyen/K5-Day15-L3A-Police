import json
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import classification_report, confusion_matrix
from transformers import PhobertTokenizer

MODEL_DIR = "finetune/saved_model"

class LegalDocumentRankPredictor:
    def __init__(self, model_dir: str = "finetune/saved_model/best_model"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = PhobertTokenizer.from_pretrained("vinai/phobert-base-v2")
        self.model = AutoModelForSequenceClassification.from_pretrained(model_dir).to(self.device)
        self.model.eval()

    def predict(self, text: str) -> dict:
        inputs = self.tokenizer(
            text,
            truncation=True,
            max_length=256,
            return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]
            predicted_label_id = torch.argmax(probs).item()
            confidence = probs[predicted_label_id].item()

        # Đọc trực tiếp nhãn được lưu bên trong model config
        label_name = self.model.config.id2label[predicted_label_id]

        return {
            "label_id": predicted_label_id,
            "label_name": label_name,
            "confidence": round(confidence, 4)
        }

def evaluate_on_val_set(val_file: str = "finetune/data/val.jsonl"):
    predictor = LegalDocumentRankPredictor()
    
    y_true, y_pred = [], []
    with open(val_file, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            item = json.loads(line)
            y_true.append(item["label"])
            pred = predictor.predict(item["text"])
            y_pred.append(pred["label_id"])

    print("BÁO CÁO ĐỘ CHÍNH XÁC VALIDATION ")
    target_names = [predictor.model.config.id2label[i] for i in sorted(list(set(y_true + y_pred)))]
    print(classification_report(y_true, y_pred, target_names=target_names, zero_division=0))

if __name__ == "__main__":
    evaluate_on_val_set()