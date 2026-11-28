import hmac
import os
import logging
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from .max_adapter import MaxAdapter
from .dispatcher import Dispatcher

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
app = FastAPI(title="MultiCraft AI Bot")
max_api = MaxAdapter()
dispatcher = Dispatcher()

@app.get("/health")
async def health():
    return {"ok": True, "service": "multicraft-ai-bot", "max_configured": max_api.configured}

@app.post("/max/webhook")
async def max_webhook(request: Request):
    expected = os.getenv("MAX_WEBHOOK_SECRET", "")
    supplied = request.headers.get("X-Max-Bot-Api-Secret", "")
    if not expected or not hmac.compare_digest(expected, supplied):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    update = await request.json()
    if update.get("update_type") != "message_created":
        return {"ok": True}

    message = update.get("message") or {}
    body = message.get("body") or {}
    text = body.get("text") or ""
    sender = message.get("sender") or {}
    recipient = message.get("recipient") or {}
    sender_id = sender.get("user_id")
    chat_id = recipient.get("chat_id") or update.get("chat_id")

    if not text or sender_id is None:
        return {"ok": True}

    # Не логируем тело сообщения: оно может содержать личные данные.
    async def reply(answer: str):
        if chat_id is not None:
            await max_api.send_message(answer, chat_id=int(chat_id))
        else:
            await max_api.send_message(answer, user_id=int(sender_id))

    await dispatcher.handle(text, int(sender_id), reply)
    return {"ok": True}
