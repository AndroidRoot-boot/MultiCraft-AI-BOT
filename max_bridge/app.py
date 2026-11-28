import hmac
import os
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from bot.dispatcher import Dispatcher
from bot.max_adapter import MaxAdapter

load_dotenv()

MAX_API = "https://platform-api2.max.ru"
app = FastAPI(
    title="MAX Bridge for ChatGPT",
    version="0.2.0",
    description="Authenticated ChatGPT bridge and webhook receiver for the official MAX Bot API.",
)

max_api = MaxAdapter()
dispatcher = Dispatcher()


class OutgoingMessage(BaseModel):
    user_id: int = Field(gt=0, description="MAX user ID")
    text: str = Field(min_length=1, max_length=4000)


def require_bridge_secret(authorization: str) -> None:
    expected = os.getenv("BRIDGE_SECRET", "")
    supplied = authorization.removeprefix("Bearer ").strip()
    if not expected or not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/health")
async def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "MAX Bridge",
        "version": "0.2.0",
        "max_bot_configured": max_api.configured,
    }


@app.post("/max/send")
async def send_to_max(
    message: OutgoingMessage,
    authorization: str = Header(default=""),
) -> dict[str, Any]:
    require_bridge_secret(authorization)

    token = os.getenv("MAX_BOT_TOKEN", "").strip()
    if not token:
        raise HTTPException(status_code=503, detail="MAX bot token is not configured")

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{MAX_API}/messages",
                headers={"Authorization": token},
                params={"user_id": message.user_id},
                json={"text": message.text},
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"MAX API returned HTTP {exc.response.status_code}",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Could not reach MAX API") from exc

    try:
        payload = response.json()
    except ValueError:
        payload = {"accepted": True}

    return {"ok": True, "result": payload}


@app.post("/max/webhook")
async def receive_max_webhook(
    request: Request,
    x_max_bot_api_secret: str = Header(default=""),
) -> dict[str, bool]:
    expected = os.getenv("MAX_WEBHOOK_SECRET", "")
    if not expected or not hmac.compare_digest(x_max_bot_api_secret, expected):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    update = await request.json()
    if not isinstance(update, dict) or update.get("update_type") != "message_created":
        return {"ok": True}

    message = update.get("message") or {}
    body = message.get("body") or {}
    incoming_text = body.get("text") or ""
    sender = message.get("sender") or {}
    recipient = message.get("recipient") or {}
    sender_id = sender.get("user_id")
    chat_id = recipient.get("chat_id") or update.get("chat_id")

    if not incoming_text or sender_id is None:
        return {"ok": True}

    async def reply(answer: str) -> None:
        if chat_id is not None:
            await max_api.send_message(answer, chat_id=int(chat_id))
        else:
            await max_api.send_message(answer, user_id=int(sender_id))

    await dispatcher.handle(incoming_text, int(sender_id), reply)
    return {"ok": True}


@app.post("/admin/register-max-webhook")
async def register_max_webhook(request: Request) -> dict[str, Any]:
    setup_secret = os.getenv("BOT_SETUP_SECRET", "").strip()
    supplied = request.headers.get("X-Setup-Secret", "").strip()
    if not setup_secret or not hmac.compare_digest(setup_secret, supplied):
        raise HTTPException(status_code=401, detail="Invalid setup secret")

    webhook_url = os.getenv("MAX_WEBHOOK_URL", "").strip()
    webhook_secret = os.getenv("MAX_WEBHOOK_SECRET", "").strip()
    if not webhook_url.startswith("https://") or not webhook_secret:
        raise HTTPException(
            status_code=400,
            detail="A public HTTPS MAX_WEBHOOK_URL and MAX_WEBHOOK_SECRET are required",
        )

    try:
        result = await max_api.subscribe_webhook(webhook_url, webhook_secret)
        return {"ok": True, "result": result}
    except Exception as exc:
        raise HTTPException(status_code=502, detail="MAX webhook registration failed") from exc
