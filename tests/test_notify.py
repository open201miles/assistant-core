# SPDX-License-Identifier: MIT
"""Contract tests for the neutral notification core."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest

from assistant_core import (
    ChannelConfig,
    NotificationRecord,
    NotificationService,
    resolve_secret_refs,
    send_discord_webhook,
    send_email,
    send_slack,
    send_telegram,
    send_webhook,
    tag_text,
)


class MemoryStorage:
    def __init__(self) -> None:
        self.channels: dict[str, ChannelConfig] = {}
        self.records: list[NotificationRecord] = []
        self.marked: list[tuple[int, str, str]] = []

    def get_channel(self, channel: str) -> ChannelConfig | None:
        return self.channels.get(channel)

    def enqueue(self, connector_name: str, recipient: str, content: str, created_at: str) -> int:
        record = NotificationRecord(
            id=len(self.records) + 1,
            connector_name=connector_name,
            recipient=recipient,
            content=content,
            processed=False,
            created_at=created_at,
        )
        self.records.append(record)
        return record.id

    def mark_sent(self, message_id: int, connector_name: str, sent_at: str) -> None:
        self.marked.append((message_id, connector_name, sent_at))
        self.records[message_id - 1] = replace(self.records[message_id - 1], processed=True)
        channel = connector_name.removeprefix("notify_")
        current = self.channels[channel]
        self.channels[channel] = replace(
            current,
            last_used=sent_at,
            success_count=current.success_count + 1,
        )

    def upsert_channel(
        self,
        channel: str,
        endpoint: str,
        auth_type: str,
        auth_config: str,
        updated_at: str,
    ) -> None:
        current = self.channels.get(channel)
        previous_auth = current.auth_config if current else ""
        self.channels[channel] = ChannelConfig(
            name=f"notify_{channel}",
            channel=channel,
            endpoint=endpoint,
            auth_config=auth_config or previous_auth,
            is_active=True,
            last_used=current.last_used if current else None,
            success_count=current.success_count if current else 0,
        )

    def list_channels(self) -> list[ChannelConfig]:
        return sorted(self.channels.values(), key=lambda item: item.name)

    def history(self, limit: int) -> list[NotificationRecord]:
        return list(reversed(self.records))[:limit]

    def sender_tag(self, channel: str) -> str:
        config = self.channels.get(channel)
        if not config or not config.auth_config:
            return ""
        return str(json.loads(config.auth_config).get("sender_tag", ""))


@pytest.fixture
def storage() -> MemoryStorage:
    return MemoryStorage()


def configured(storage: MemoryStorage, channel: str = "webhook", **kwargs) -> ChannelConfig:
    item = ChannelConfig(
        name=f"notify_{channel}",
        channel=channel,
        endpoint=kwargs.get("endpoint", "https://example.test/hook"),
        auth_config=kwargs.get("auth_config", ""),
        is_active=kwargs.get("is_active", True),
        last_used=None,
        success_count=0,
    )
    storage.channels[channel] = item
    return item


def test_service_rejects_missing_text(storage):
    service = NotificationService(storage, lambda *_: True)
    result = service.send("webhook", "")
    assert result.status == "invalid" and result.ok is False
    assert storage.records == []


def test_dry_run_never_reads_or_writes_storage(storage):
    service = NotificationService(storage, lambda *_: pytest.fail("dispatch called"))
    result = service.send("webhook", "hello", dry_run=True)
    assert result.status == "dry-run" and result.ok is True
    assert storage.records == []


def test_unconfigured_and_disabled_channels_do_not_queue(storage):
    service = NotificationService(storage, lambda *_: True)
    assert service.send("webhook", "hello").status == "unconfigured"
    configured(storage, is_active=False)
    assert service.send("webhook", "hello").status == "disabled"
    assert storage.records == []


def test_send_queues_before_dispatch_and_reports_pending(storage):
    configured(storage)

    def dispatch(channel, endpoint, auth_config, text):
        assert storage.records[0].content == "hello"
        assert (channel, endpoint, auth_config, text) == (
            "webhook",
            "https://example.test/hook",
            "",
            "hello",
        )
        return False

    result = NotificationService(storage, dispatch).send("webhook", "hello")
    assert result.status == "queued" and result.ok is True and result.message_id == 1
    assert storage.marked == []


def test_dispatch_exception_preserves_queued_notification(storage):
    configured(storage)

    def dispatch(*_args):
        raise RuntimeError("injected connector failed")

    result = NotificationService(storage, dispatch).send("webhook", "keep this")
    assert result.status == "queued"
    assert result.message_id == 1
    assert storage.records[0].content == "keep this"
    assert storage.marked == []


def test_success_marks_only_the_enqueued_message(storage):
    configured(storage, channel="discord", endpoint="https://discord.test/hook")
    service = NotificationService(storage, lambda *_: True, clock=lambda: "2026-09-09 07:20:00")
    result = service.send("discord", "same text")
    assert result.status == "sent" and result.message_id == 1
    assert storage.marked == [(1, "notify_discord", "2026-09-09 07:20:00")]
    assert storage.channels["discord"].success_count == 1


def test_setup_validates_channel_and_preserves_secret_references(storage):
    service = NotificationService(storage, lambda *_: False, clock=lambda: "2026-09-09 07:21:00")
    with pytest.raises(ValueError, match="fax"):
        service.setup("fax")
    config = service.setup(
        "email",
        endpoint="smtp.example.test",
        token_ref="notify_email_password",
        email="user@example.test",
    )
    assert config.channel == "email"
    auth = json.loads(config.auth_config)
    assert auth == {
        "_secret_refs": {"token": "notify_email_password"},
        "email": "user@example.test",
    }


def test_setup_dry_run_has_no_storage_effect(storage):
    service = NotificationService(storage, lambda *_: False)
    result = service.setup("slack", endpoint="https://slack.test", dry_run=True)
    assert result.channel == "slack"
    assert storage.channels == {}


def test_test_message_uses_same_send_path(storage):
    configured(storage, channel="telegram", endpoint="")
    service = NotificationService(storage, lambda *_: False, clock=lambda: "2026-09-09 07:22:33")
    result = service.test("telegram")
    assert result.status == "queued"
    assert storage.records[0].content == "Test notification (07:22:33)"


def test_list_and_history_delegate_without_creating_schema(storage):
    configured(storage, channel="telegram", endpoint="")
    service = NotificationService(storage, lambda *_: False)
    service.send("telegram", "hello")
    assert [item.channel for item in service.list_channels()] == ["telegram"]
    assert [item.content for item in service.history(1)] == ["hello"]


def test_tag_text_uses_storage_owned_configuration(storage):
    configured(storage, channel="telegram", auth_config='{"sender_tag":"BACH-BOT"}')
    assert tag_text("Hallo", "telegram", storage) == "[BACH-BOT] Hallo"
    assert tag_text("", "telegram", storage) == ""
    assert tag_text("Hallo", "webhook", storage) == "Hallo"


def test_telegram_sender_uses_injected_connector_and_storage_tag(storage):
    configured(storage, channel="telegram", auth_config='{"sender_tag":"BACH-BOT"}')

    class Connector:
        def __init__(self):
            self.sent = []
            self.disconnected = False

        def send_message(self, recipient, text):
            self.sent.append((recipient, text))
            return True

        def disconnect(self):
            self.disconnected = True

    connector = Connector()
    assert send_telegram("Hallo", storage, lambda: connector) is True
    assert connector.sent == [("", "[BACH-BOT] Hallo")]
    assert connector.disconnected is True


def test_secret_resolution_ignores_plaintext_and_uses_references():
    seen = []

    def resolver(key):
        seen.append(key)
        return "from-keyring"

    result = resolve_secret_refs(
        '{"token":"plaintext","password":"also-plain","email":"user@example.test",'
        '"_secret_refs":{"token":"notify_email_password"}}',
        resolver,
    )
    assert result == {"email": "user@example.test", "token": "from-keyring"}
    assert seen == ["notify_email_password"]


class Response:
    status = 204

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None


@pytest.mark.parametrize(
    ("sender", "payload"),
    [
        (send_webhook, {"text": "hello", "source": "consumer"}),
        (send_discord_webhook, {"content": "hello"}),
        (send_slack, {"text": "hello"}),
    ],
)
def test_webhook_senders_use_json_and_bounded_timeout(sender, payload):
    captured = {}

    def opener(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return Response()

    kwargs = {"source": "consumer"} if sender is send_webhook else {}
    assert sender("https://example.test/hook", "hello", opener=opener, **kwargs) is True
    assert json.loads(captured["request"].data) == payload
    assert captured["timeout"] == 10


def test_webhook_sender_fails_closed():
    def opener(*_args, **_kwargs):
        raise OSError("offline")

    assert send_webhook("https://example.test", "hello", opener=opener) is False


def test_email_sender_uses_resolved_secret_and_self_address():
    captured = {}

    class SMTP:
        def __init__(self, server, port, timeout):
            captured.update(server=server, port=port, timeout=timeout)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def login(self, email, password):
            captured.update(email=email, password=password)

        def send_message(self, message):
            captured["message"] = message

    auth = '{"email":"user@example.test","_secret_refs":{"token":"mail-key"}}'
    assert send_email(
        "smtp.example.test",
        auth,
        "hello",
        secret_resolver=lambda key: "secret" if key == "mail-key" else None,
        smtp_ssl=SMTP,
        subject="BACH Benachrichtigung",
    ) is True
    assert captured["password"] == "secret"
    assert captured["message"]["To"] == "user@example.test"


def test_email_sender_without_complete_credentials_fails_closed():
    assert send_email("smtp.example.test", "{}", "hello", secret_resolver=lambda _key: None) is False
