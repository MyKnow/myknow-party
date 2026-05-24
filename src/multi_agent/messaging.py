from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import requests


class Messenger(Protocol):
    channel: str

    def send(self, text: str) -> str:
        """Send text to a channel/user and return delivery id or status."""


@dataclass
class DiscordWebhookMessenger:
    webhook_url: str
    channel: str = "discord"

    def send(self, text: str) -> str:
        response = requests.post(self.webhook_url, json={"content": text}, timeout=10)
        response.raise_for_status()
        return f"discord:{response.status_code}"


@dataclass
class KakaoTalkMessenger:
    channel: str = "kakaotalk"

    def send(self, text: str) -> str:
        raise NotImplementedError(
            "KakaoTalk 연동은 카카오 비즈니스 메시지/알림톡 API 키 설정 후 구현하세요."
        )


@dataclass
class IMessageMessenger:
    channel: str = "imessage"

    def send(self, text: str) -> str:
        raise NotImplementedError(
            "iMessage 연동은 macOS 자동화(AppleScript/Shortcuts 브리지) 환경이 필요합니다."
        )
