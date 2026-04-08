from transformers import BertTokenizer, BertForSequenceClassification, Trainer, TrainingArguments
import torch

texts = [
    "my wallet was stolen",
    "there is a car accident",
    "heavy rain and flooding",
    "planning a trip to goa"
]

labels = [0, 1, 2, 3]  # Theft, Accident, Flood, Travel

tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")

encodings = tokenizer(texts, truncation=True, padding=True)

class Dataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __getitem__(self, idx):
        item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.labels)

dataset = Dataset(encodings, labels)

model = BertForSequenceClassification.from_pretrained("bert-base-uncased", num_labels=4)

training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=3,
    per_device_train_batch_size=4
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset
)

trainer.train()

model.save_pretrained("./bert_model")
tokenizer.save_pretrained("./bert_model")