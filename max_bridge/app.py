import hmac
import os
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

load_dotenv()

MAX_API = "https://platform-api2.max.ru"
app = FastAPI(
    title="MAX Bridge for ChatGPT",
    version="0.1.0",
    description="A small authenticated bridge to the official MAX Bot API.",
)


class OutgoingMessage(BaseModel):
    user_id: int = Field(gt=0, description="MAX user ID")
    text: str = Field(min_length=1, max_length=4000)


def require_bridge_secret(authorization: str) -> None:
    expected = os.getenv("BRIDGE_SECRET", "")
    supplied = authorization.removeprefix("Bearer ").strip()
    if not expected or not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "MAX Bridge", "version": "0.1.0"}


@app.post("/max/send")
async def send_to_max(
    message: OutgoingMessage,
    authorization: str = Header(default=""),
) -> dict[str, Any]:
    require_bridge_secret(authorization)

    token = os.getenv("MAX_BOT_TOKEN", "")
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
        # Do not expose upstream response bodies, which may contain sensitive details.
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

    # First version acknowledges updates without storing their contents.
    # A later integration step can safely forward allowed events to the game bot.
    await request.json()
    return {"ok": True}
