"""
企业微信回调接口

WeCom callback endpoint for receiving messages and events.
Handles URL verification (GET) and message processing (POST).
"""

import logging

from fastapi import APIRouter, Query, Request, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.utils.crypto import WeworkCrypto
from app.services.message import MessageService

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()


def get_crypto() -> WeworkCrypto:
    return WeworkCrypto(
        token=settings.WEWORK_TOKEN,
        encoding_aes_key=settings.WEWORK_ENCODING_AES_KEY,
        corp_id=settings.WEWORK_CORP_ID,
    )


@router.get("/wework")
async def verify_callback(
    msg_signature: str = Query(..., description="签名"),
    timestamp: str = Query(..., description="时间戳"),
    nonce: str = Query(..., description="随机数"),
    echostr: str = Query(..., description="加密的随机字符串"),
):
    """
    企业微信回调URL验证接口

    WeCom will call this endpoint with GET method to verify the callback URL.
    We need to decrypt the echostr and return it.
    """
    crypto = get_crypto()

    if not crypto.verify_signature(msg_signature, timestamp, nonce, echostr):
        logger.warning("Signature verification failed")
        return PlainTextResponse("signature verification failed", status_code=403)

    # Decrypt echostr and return
    try:
        decrypted = crypto.decrypt(echostr)
        return PlainTextResponse(decrypted)
    except Exception as e:
        logger.error("Failed to decrypt echostr: %s", e)
        return PlainTextResponse("decryption failed", status_code=400)


@router.post("/wework")
async def receive_callback(
    request: Request,
    msg_signature: str = Query(..., description="签名"),
    timestamp: str = Query(..., description="时间戳"),
    nonce: str = Query(..., description="随机数"),
    db: Session = Depends(get_db),
):
    """
    企业微信消息回调接口

    WeCom will call this endpoint with POST method when a message/event occurs.
    We decrypt the message, process it through the routing engine, and respond.
    """
    body = await request.body()
    xml_body = body.decode("utf-8")

    # Verify signature
    crypto = get_crypto()
    xml_data = WeworkCrypto.parse_xml(xml_body)
    encrypt_data = xml_data.get("Encrypt", "")

    if not crypto.verify_signature(msg_signature, timestamp, nonce, encrypt_data):
        logger.warning("POST signature verification failed")
        return PlainTextResponse("signature verification failed", status_code=403)

    # Process message
    try:
        service = MessageService(db)
        await service.handle_callback(xml_body)
    except Exception as e:
        logger.error("Failed to process callback: %s", e)

    # WeCom expects "success" response
    return PlainTextResponse("success")
