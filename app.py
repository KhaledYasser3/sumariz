from flask import Flask, request, jsonify
from transformers import AutoModelForSeq2SeqLM, T5Tokenizer
import torch

app = Flask(__name__)

model_name = "Muhamed1223/mt5-summarizer-ar-en"

# تحميل الموديل
tokenizer = T5Tokenizer.from_pretrained(model_name, use_fast=False)
model = AutoModelForSeq2SeqLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    low_cpu_mem_usage=True
)

@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json()
    text = data.get("text", "")

    if not text.strip():
        return jsonify({"error": "no text provided"}), 400

    inputs = tokenizer("summarize: " + text, return_tensors="pt", truncation=True)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_length=150,
            min_length=20,
            num_beams=2
        )

    summary = tokenizer.decode(output[0], skip_special_tokens=True)
    return jsonify({"summary": summary})

@app.route("/", methods=["GET"])
def home():
    return "🚀 Summarizer API is Running!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
