# SPDX-License-Identifier: MIT
"""assistant-core: neutral domain core for assistant systems (BACH, OCEAN, unified-gui).

Wave 1 ships the message domain (orders and replies). Wave 3 adds the notify
core with a storage adapter. Both are consumer-agnostic and own no data canon.
"""
from .life import ExchangeNotPrepared, Life
from .messages import (
    DEFAULT_RECIPIENTS,
    POLL_SECONDS,
    MessageStore,
    OrderWorker,
    default_db_path,
    file_reply,
    pending_orders,
    run_once,
    start_worker,
)
from .notify import (
    CHANNELS,
    ChannelConfig,
    NotificationRecord,
    NotificationService,
    NotifyStorage,
    SendResult,
    resolve_secret_refs,
    send_discord_webhook,
    send_email,
    send_slack,
    send_telegram,
    send_webhook,
    tag_text,
)

__version__ = "0.2.2"
__all__ = [
    "CHANNELS",
    "DEFAULT_RECIPIENTS",
    "POLL_SECONDS",
    "ChannelConfig",
    "ExchangeNotPrepared",
    "Life",
    "MessageStore",
    "NotificationRecord",
    "NotificationService",
    "NotifyStorage",
    "OrderWorker",
    "SendResult",
    "__version__",
    "default_db_path",
    "file_reply",
    "pending_orders",
    "resolve_secret_refs",
    "run_once",
    "send_discord_webhook",
    "send_email",
    "send_slack",
    "send_telegram",
    "send_webhook",
    "start_worker",
    "tag_text",
]
