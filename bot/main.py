import logging
from fastapi import FastAPI, Request
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
app = FastAPI(title="MultiCraft AI Bot")

@app.get("/health")
async def health():
    return {"ok": True, "service": "multicraft-ai-bot"}

@app.post("/max/webhook")
async def max_webhook(request: Request):
    # Не логируем тело запроса: там могут быть личные сообщения и секреты.
    # Формат события и проверку подписи добавим по официальной документации MAX.
    return {"ok": False, "detail": "MAX adapter is not configured"}
