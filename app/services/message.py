"""
消息处理服务

Service for processing incoming WeCom callback messages.
Orchestrates message parsing, routing, and notification.
"""

import logging

from sqlalchemy.orm import Session

from app.services.router import RoutingEngine
from app.services.wework import WeworkService
from app.utils.crypto import WeworkCrypto
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class MessageService:
    """Handles incoming WeCom messages and orchestrates routing."""

    def __init__(self, db: Session):
        self.db = db
        self.router = RoutingEngine(db)
        self.wework = WeworkService()
        self.crypto = WeworkCrypto(
            token=settings.WEWORK_TOKEN,
            encoding_aes_key=settings.WEWORK_ENCODING_AES_KEY,
            corp_id=settings.WEWORK_CORP_ID,
        )

    async def handle_callback(self, xml_body: str) -> str | None:
        """
        Handle a WeCom callback message.

        Flow:
        1. Parse the XML body
        2. Decrypt the message
        3. Extract message info
        4. Route to appropriate staff
        5. Notify the staff member
        """
        # Parse the encrypted XML
        xml_data = WeworkCrypto.parse_xml(xml_body)
        encrypt_data = xml_data.get("Encrypt", "")

        if not encrypt_data:
            logger.warning("No encrypted data in callback")
            return None

        # Decrypt the message
        decrypted_xml = self.crypto.decrypt(encrypt_data)
        msg_data = WeworkCrypto.parse_xml(decrypted_xml)

        msg_type = msg_data.get("MsgType", "")
        msg_id = msg_data.get("MsgId", "")
        from_user = msg_data.get("FromUserName", "")
        to_user = msg_data.get("ToUserName", "")

        # Extract content based on message type
        content = self._extract_content(msg_data, msg_type)

        logger.info(
            "Received message: type=%s, from=%s, msg_id=%s",
            msg_type,
            from_user,
            msg_id,
        )

        # Route the message
        staff = self.router.route_message(
            from_external_userid=from_user,
            msg_type=msg_type,
            content=content,
            msg_id=msg_id,
        )

        if staff:
            # Notify the assigned staff
            try:
                await self.wework.send_notification(
                    staff_userid=staff.wework_userid,
                    customer_name=from_user,
                    message_content=content[:200] if content else "[非文本消息]",
                )
            except Exception as e:
                logger.error("Failed to notify staff %s: %s", staff.name, e)

            return staff.wework_userid
        else:
            logger.warning("No staff available for message %s", msg_id)
            return None

    @staticmethod
    def _extract_content(msg_data: dict, msg_type: str) -> str:
        """Extract message content based on message type."""
        if msg_type == "text":
            return msg_data.get("Content", "")
        elif msg_type == "image":
            return msg_data.get("PicUrl", "")
        elif msg_type == "voice":
            return msg_data.get("MediaId", "")
        elif msg_type == "video":
            return msg_data.get("MediaId", "")
        elif msg_type == "link":
            return msg_data.get("Title", "") + " " + msg_data.get("Url", "")
        else:
            return ""
