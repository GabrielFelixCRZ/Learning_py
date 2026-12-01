"""Classifica resíduos pela webcam e mostra o resultado em http://127.0.0.1:5000.

O modelo CLIP é carregado do Hugging Face na primeira execução e requer conexão
com a internet nesse primeiro uso. A câmera padrão é o dispositivo 0.
"""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path

import cv2
import torch
from flask import Flask, jsonify, render_template
from PIL import Image
from transformers import CLIPModel, CLIPProcessor


BASE_DIR = Path(__file__).resolve().parent
MODEL_NAME = os.getenv("CLIP_MODEL", "openai/clip-vit-base-patch32")
CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.32"))
MIN_MARGIN = float(os.getenv("MIN_MARGIN", "0.02"))
UPDATE_INTERVAL = float(os.getenv("UPDATE_INTERVAL", "0.8"))

# As cores seguem a Resolução CONAMA 275/2001: azul para papel,
# verde para vidro e marrom para resíduos orgânicos.
CLASSES = {
    "Organico": {
        "color": "#8B4513",
        "prompts": [
            "a photo of organic waste, food scraps, fruit peels, vegetables or leftovers",
            "a photo of compostable food waste in a bin",
            "a close-up photo of banana peel, apple core, or discarded food",
        ],
    },
    "Papel": {
        "color": "#1565C0",
        "prompts": [
            "a photo of paper waste, cardboard, newspaper, or a paper box for recycling",
            "a photo of recyclable sheets of paper in a bin",
            "a close-up photo of a used cardboard box or newspaper",
        ],
    },
    "Vidro": {
        "color": "#218838",
        "prompts": [
            "a photo of glass waste, a glass bottle or jar for recycling",
            "a photo of a broken glass bottle in a recycling bin",
            "a close-up photo of a transparent glass jar or bottle",
        ],
    },
}
OTHER_PROMPTS = [
    "a photo of plastic or metal waste for recycling",
    "a photo of electronics, fabric, or another kind of waste",
    "a photo of an object that is not paper, glass, or organic waste",
]
ALL_PROMPTS = [prompt for category in CLASSES.values() for prompt in category["prompts"]] + OTHER_PROMPTS
PROMPT_CLASSES = (
    [name for name, category in CLASSES.items() for _ in category["prompts"]]
    + ["Não identificado"] * len(OTHER_PROMPTS)
)

app = Flask(__name__, template_folder="templates", static_folder="static")
_state_lock = threading.Lock()
_state = {"label": "Aguardando câmera", "color": "#424242", "confidence": None}
_stop_event = threading.Event()


def classify_frame(frame, model, processor, device):
    """Retorna a melhor classe quando confiança e distância forem suficientes."""
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    inputs = processor(text=ALL_PROMPTS, images=Image.fromarray(rgb), return_tensors="pt", padding=True)
    inputs = {key: value.to(device) for key, value in inputs.items()}
    with torch.inference_mode():
        logits = model(**inputs).logits_per_image[0].cpu()

    names = [*CLASSES, "Não identificado"]
    category_logits = {
        name: max(float(score) for score, prompt_class in zip(logits, PROMPT_CLASSES) if prompt_class == name)
        for name in names
    }
    probabilities = torch.tensor([category_logits[name] for name in names]).softmax(dim=0).tolist()
    category_scores = dict(zip(names, probabilities))
    ranked = sorted(category_scores.items(), key=lambda item: item[1], reverse=True)
    best_name, best_score = ranked[0]
    second_score = ranked[1][1]
    if best_name == "Não identificado" or best_score < MIN_CONFIDENCE or best_score - second_score < MIN_MARGIN:
        return "Não identificado", "#424242", best_score
    return best_name, CLASSES[best_name]["color"], best_score


def camera_worker():
    """Abre a webcam, classifica frames e publica somente o último resultado."""
    global _state
    device = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        model = CLIPModel.from_pretrained(MODEL_NAME).to(device).eval()
        processor = CLIPProcessor.from_pretrained(MODEL_NAME)
    except Exception as exc:
        with _state_lock:
            _state = {"label": "Erro ao carregar modelo", "color": "#424242", "confidence": None}
        print(f"Não foi possível carregar {MODEL_NAME}: {exc}")
        return

    camera = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
    if not camera.isOpened():
        with _state_lock:
            _state = {"label": "Câmera não encontrada", "color": "#424242", "confidence": None}
        print(f"Não foi possível abrir a câmera de índice {CAMERA_INDEX}.")
        return

    try:
        while not _stop_event.is_set():
            ok, frame = camera.read()
            if not ok:
                time.sleep(0.2)
                continue
            try:
                label, color, confidence = classify_frame(frame, model, processor, device)
                with _state_lock:
                    _state = {"label": label, "color": color, "confidence": round(confidence, 3)}
            except Exception as exc:
                print(f"Falha ao classificar imagem: {exc}")
                time.sleep(0.5)
            _stop_event.wait(UPDATE_INTERVAL)
    finally:
        camera.release()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/result")
def result():
    with _state_lock:
        return jsonify(_state)


def main():
    worker = threading.Thread(target=camera_worker, name="webcam-classifier", daemon=True)
    worker.start()
    print("Abra http://127.0.0.1:5000 no navegador. Pressione Ctrl+C para encerrar.")
    try:
        app.run(host="127.0.0.1", port=5000, debug=False, threaded=True, use_reloader=False)
    finally:
        _stop_event.set()
        worker.join(timeout=3)


if __name__ == "__main__":
    main()
