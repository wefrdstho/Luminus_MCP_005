from transformers import BertTokenizer, BertForSequenceClassification
import torch

MODEL_PATH = "./bert_model"

# Labels must match the order in train_bert.py: 0:Theft, 1:Accident, 2:Flood, 3:Travel, 4:General
labels = ["Theft", "Accident", "Flood", "Travel", "General"]

try:
    tokenizer = BertTokenizer.from_pretrained(MODEL_PATH)
    model = BertForSequenceClassification.from_pretrained(MODEL_PATH)
    model.eval()
    print("[SUCCESS] BERT loaded")

except Exception as e:
    print("[WARNING] BERT failed, using fallback:", e)
    tokenizer = None
    model = None


def fallback_intent(text):
    text = text.lower()
    if "theft" in text or "stolen" in text:
        return "Theft", 0.6
    elif "accident" in text or "crash" in text:
        return "Accident", 0.6
    elif "rain" in text or "flood" in text:
        return "Flood", 0.6
    elif "travel" in text or "trip" in text:
        return "Travel", 0.6
    return "General", 0.5


def predict_intent(text):
    if model is None:
        return fallback_intent(text)

    try:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
        outputs = model(**inputs)

        logits = outputs.logits
        predicted_class_id = torch.argmax(logits, dim=1).item()

        # Handle index out of range just in case
        if predicted_class_id >= len(labels):
            return "General", 0.5

        confidence = torch.softmax(logits, dim=1)[0][predicted_class_id].item()

        return labels[predicted_class_id], confidence

    except Exception:
        return fallback_intent(text)