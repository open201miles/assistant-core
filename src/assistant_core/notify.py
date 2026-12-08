# SPDX-License-Identifier: MIT
"""Consumer-neutral notification core with an injected storage boundary.

The consumer owns configuration and message history.  This module never opens
or creates a database; it coordinates queue-before-send semantics and provides
the channel senders formerly embedded in BACH's ``hub/notify.py``.
"""

from __future__ import annotations

import json
import smtplib
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from email.mime.text import MIMEText
from typing import Any, Protocol

CHANNELS = ("discord", "signal", "email", "telegram", "webhook", "slack")


@dataclass(frozen=True)
class ChannelConfig:
    """One consumer-owned notification channel."""

    name: str
    channel: str
    endpoint: str
    auth_config: str
    is_active: bool
    last_used: str | None
    success_count: int


@dataclass(frozen=True)
class NotificationRecord:
    """A queued or delivered notification from the consumer's history."""

    id: int
    connector_name: str
    recipient: str
    content: str
    processed: bool
    created_at: str


@dataclass(frozen=True)
class SendResult:
    """Structured outcome; consumers choose their own UI wording."""

    status: str
    channel: str
    text: str
    message_id: int | None = None

    @property
    def ok(self) -> bool:
        return self.status in {"dry-run", "queued", "sent"}


class NotifyStorage(Protocol):
    """Persistence seam implemented by BACH or another consumer."""

    def get_channel(self, channel: str) -> ChannelConfig | None: ...

    def enqueue(self, connector_name: str, recipient: str, content: str, created_at: str) -> int: ...

    def mark_sent(self, message_id: int, connector_name: str, sent_at: str) -> None: ...

    def upsert_channel(
        self,
        channel: str,
        endpoint: str,
        auth_type: str,
        auth_config: str,
        updated_at: str,
    ) -> None: ...

    def list_channels(self) -> list[ChannelConfig]: ...

    def history(self, limit: int) -> list[NotificationRecord]: ...

    def sender_tag(self, channel: str) -> str: ...


DispatchFn = Callable[[str, str, str, str], bool]
ClockFn = Callable[[], str]
SecretResolver = Callable[[str], str | None]


class TelegramConnector(Protocol):
    """Minimal connector seam required by the neutral Telegram sender."""

    def send_message(self, recipient: str, text: str) -> bool: ...

    def disconnect(self) -> None: ...


TelegramConnectorFactory = Callable[[], TelegramConnector | None]


def _clock() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # noqa: DTZ005 - consumer storage uses local timestamps.


class NotificationService:
    """Queue notifications and dispatch them through an injected sender."""

    CHANNELS = CHANNELS

    def __init__(self, storage: NotifyStorage, dispatch: DispatchFn, clock: ClockFn = _clock) -> None:
        self.storage = storage
        self.dispatch = dispatch
        self.clock = clock

    def send(self, channel: str, text: str, dry_run: bool = False) -> SendResult:
        channel = channel.lower()
        if not text:
            return SendResult("invalid", channel, text)
        if dry_run:
            return SendResult("dry-run", channel, text)

        config = self.storage.get_channel(channel)
        if config is None:
            return SendResult("unconfigured", channel, text)
        if not config.is_active:
            return SendResult("disabled", channel, text)

        now = self.clock()
        message_id = self.storage.enqueue(config.name, config.endpoint or channel, text, now)
        sent = False
        try:
            sent = bool(self.dispatch(channel, config.endpoint, config.auth_config, text))
        except Exception:  # noqa: BLE001 - injected dispatch failures leave the persisted message queued.
            sent = False
        if sent:
            self.storage.mark_sent(message_id, config.name, now)
            return SendResult("sent", channel, text, message_id)
        return SendResult("queued", channel, text, message_id)

    def setup(
        self,
        channel: str,
        endpoint: str = "",
        token_ref: str = "",
        email: str = "",
        dry_run: bool = False,
    ) -> ChannelConfig:
        channel = channel.lower()
        if channel not in self.CHANNELS:
            raise ValueError(f"unknown notification channel: {channel}")

        auth: dict[str, object] = {}
        if token_ref:
            auth["_secret_refs"] = {"token": token_ref}
        if email:
            auth["email"] = email
        auth_config = json.dumps(auth, ensure_ascii=False) if auth else ""
        now = self.clock()
        proposed = ChannelConfig(
            name=f"notify_{channel}",
            channel=channel,
            endpoint=endpoint,
            auth_config=auth_config,
            is_active=True,
            last_used=None,
            success_count=0,
        )
        if dry_run:
            return proposed

        self.storage.upsert_channel(
            channel,
            endpoint,
            "keyring" if token_ref else "none",
            auth_config,
            now,
        )
        return self.storage.get_channel(channel) or proposed

    def test(self, channel: str, text: str | None = None, dry_run: bool = False) -> SendResult:
        stamp = self.clock().split()[-1]
        message = text or f"Test notification ({stamp})"
        return self.send(channel, message, dry_run=dry_run)

    def list_channels(self) -> list[ChannelConfig]:
        return self.storage.list_channels()

    def history(self, limit: int = 20) -> list[NotificationRecord]:
        return self.storage.history(limit)


def tag_text(text: str, channel: str, storage: NotifyStorage) -> str:
    """Prefix ``text`` with the consumer-owned sender tag when configured."""
    tag = storage.sender_tag(channel)
    return f"[{tag}] {text}" if tag and text else text


def send_telegram(
    text: str,
    storage: NotifyStorage,
    connector_factory: TelegramConnectorFactory,
) -> bool:
    """Send through an injected Telegram connector and always disconnect it."""
    connector = connector_factory()
    if connector is None:
        return False
    try:
        return bool(connector.send_message("", tag_text(text, "telegram", storage)))
    except Exception:  # noqa: BLE001 - connector failures use the existing boolean failure contract.
        return False
    finally:
        connector.disconnect()


def resolve_secret_refs(auth_config: str, resolver: SecretResolver | None = None) -> dict[str, Any]:
    """Resolve named secrets while deliberately ignoring legacy plaintext fields."""
    try:
        config = json.loads(auth_config) if auth_config else {}
    except (TypeError, json.JSONDecodeError):
        return {}
    if not isinstance(config, dict):
        return {}

    refs = config.pop("_secret_refs", {})
    for field in ("token", "password", "bot_token", "chat_id", "owner_chat_id"):
        config.pop(field, None)
    if isinstance(refs, dict) and resolver is not None:
        for field, secret_key in refs.items():
            value = resolver(str(secret_key))
            if value:
                config[str(field)] = value
    return config


def _post_json(url: str, payload: dict[str, str], opener=None) -> bool:
    opener = opener or urllib.request.urlopen
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with opener(request, timeout=10) as response:
            return response.status < 400
    except Exception:  # noqa: BLE001 - injected transport failures use the boolean failure contract.
        return False


def send_webhook(url: str, text: str, source: str = "assistant-core", opener=None) -> bool:
    return _post_json(url, {"text": text, "source": source}, opener=opener)


def send_discord_webhook(url: str, text: str, opener=None) -> bool:
    return _post_json(url, {"content": text}, opener=opener)


def send_slack(url: str, text: str, opener=None) -> bool:
    return _post_json(url, {"text": text}, opener=opener)


def send_email(
    smtp_server: str,
    auth_config: str,
    text: str,
    secret_resolver: SecretResolver | None = None,
    smtp_ssl=None,
    subject: str = "Notification",
) -> bool:
    config = resolve_secret_refs(auth_config, secret_resolver)
    email_addr = str(config.get("email", ""))
    password = str(config.get("token", ""))
    if not all((email_addr, password, smtp_server)):
        return False

    message = MIMEText(text)
    message["Subject"] = subject
    message["From"] = email_addr
    message["To"] = email_addr
    factory = smtp_ssl or smtplib.SMTP_SSL
    try:
        with factory(smtp_server, 465, timeout=15) as smtp:
            smtp.login(email_addr, password)
            smtp.send_message(message)
        return True
    except Exception:  # noqa: BLE001 - injected SMTP failures use the boolean failure contract.
        return False
