"""
企业微信 API 服务

Service for interacting with the WeCom (WeChat Work) API.
Handles access token management and message sending.
"""

import time
import logging

import httpx
import redis

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

WEWORK_API_BASE = "https://qyapi.weixin.qq.com/cgi-bin"


class WeworkService:
    """WeCom API service for sending messages and managing contacts."""

    def __init__(self):
        self.corp_id = settings.WEWORK_CORP_ID
        self.secret = settings.WEWORK_SECRET
        self.agent_id = settings.WEWORK_AGENT_ID
        self._redis = redis.from_url(settings.redis_url, decode_responses=True)
        self._http = httpx.AsyncClient(timeout=10.0)

    async def get_access_token(self) -> str:
        """Get WeCom access token, cached in Redis."""
        cache_key = f"wework:access_token:{self.corp_id}"
        token = self._redis.get(cache_key)
        if token:
            return token

        resp = await self._http.get(
            f"{WEWORK_API_BASE}/gettoken",
            params={"corpid": self.corp_id, "corpsecret": self.secret},
        )
        data = resp.json()

        if data.get("errcode") != 0:
            logger.error("Failed to get access token: %s", data)
            raise RuntimeError(f"WeCom API error: {data.get('errmsg')}")

        token = data["access_token"]
        expires_in = data.get("expires_in", 7200)
        self._redis.setex(cache_key, expires_in - 300, token)

        return token

    async def send_text_message(
        self, to_user: str, content: str, agent_id: str | None = None
    ) -> dict:
        """Send a text message to a WeCom user."""
        token = await self.get_access_token()
        payload = {
            "touser": to_user,
            "msgtype": "text",
            "agentid": agent_id or self.agent_id,
            "text": {"content": content},
        }
        resp = await self._http.post(
            f"{WEWORK_API_BASE}/message/send",
            params={"access_token": token},
            json=payload,
        )
        data = resp.json()
        if data.get("errcode") != 0:
            logger.error("Failed to send message: %s", data)
        return data

    async def send_notification(self, staff_userid: str, customer_name: str, message_content: str) -> dict:
        """Notify a staff member about a new customer message."""
        content = f"新客户消息通知\n客户: {customer_name}\n消息: {message_content}"
        return await self.send_text_message(staff_userid, content)

    async def close(self):
        """Clean up resources."""
        await self._http.aclose()
        self._redis.close()
