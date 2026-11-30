"""Telegram document routing and confirmation with synthetic metainfo and I/O."""

import asyncio
import hashlib
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from telegram import Update
from telegram.error import NetworkError

from qbitbot.startup import build_application
from tests.helpers import Message, context, torrent, update
from tests.test_persistence import async_test

INFO = b"d6:lengthi1e4:name1:x12:piece lengthi16384e6:pieces20:abcdefghijklmnopqrste"
METAINFO = b"d4:info" + INFO + b"e"
HASH = hashlib.sha1(INFO).hexdigest()


@pytest.fixture
def upload(bot, monkeypatch):
    ctx = context()
    download = AsyncMock(return_value=bytearray(METAINFO))
    file = SimpleNamespace(file_size=len(METAINFO), download_as_bytearray=download)
    ctx.bot = SimpleNamespace(get_file=AsyncMock(return_value=file))
    added = torrent(hash=HASH)
    add = Mock(return_value="Ok.")
    monkeypatch.setattr(bot, "qbit_add_file_sync", add)
    monkeypatch.setattr(
        bot,
        "qbit_torrents_info_sync",
        Mock(side_effect=lambda **kw: [torrent(), added] if add.called else [torrent()]),
    )
    ctx.application.bot_data["monitoring"] = SimpleNamespace(subscribe=AsyncMock())
    return SimpleNamespace(ctx=ctx, file=file, download=download, add=add, added=added)


def event(message, data=None, *, user=101, chat=303, chat_type="private"):
    result = update(message, data, user_id=user)
    result.effective_chat.id = chat
    result.effective_chat.type = chat_type
    result.effective_user.language_code = "en"
    message.is_accessible = True
    return result


def attachment(name="Example.TORRENT", size=len(METAINFO)):
    message = Message()
    message.document = SimpleNamespace(file_name=name, file_id="telegram-file-id", file_size=size)
    return message


async def prompt(bot, ctx, message=None):
    message = message or attachment()
    await bot.on_torrent_document(event(message), ctx)
    card = message.replies[-1]
    buttons = card.markup.inline_keyboard[0]
    return card, buttons[0].callback_data, buttons[1].callback_data


async def finish(bot, ctx):
    await asyncio.gather(*bot.search_jobs(ctx).tasks.values())


def test_application_routes_only_new_private_torrent_documents(bot):
    app = build_application(bot._SETTINGS, env={"PTB_USE_AIOHTTP": "0"}, handlers=bot)
    handlers = app.handlers[0]

    def first_handler(payload):
        incoming = Update.de_json({"update_id": 8, **payload}, app.bot)
        return next(
            (handler.callback for handler in handlers if handler.check_update(incoming)), None
        )

    message = {
        "message_id": 1,
        "date": 100,
        "chat": {"id": 101, "type": "private"},
        "document": {
            "file_id": "file",
            "file_unique_id": "unique",
            "file_name": "Example.TORRENT",
            "mime_type": "application/octet-stream",
        },
        "caption": "Optional caption",
    }
    assert first_handler({"message": message}) is bot.on_torrent_document
    assert first_handler({"edited_message": message}) is None
    assert first_handler({"message": {**message, "chat": {"id": -303, "type": "group"}}}) is None
    assert (
        first_handler(
            {"message": {**message, "document": {**message["document"], "file_name": "other.txt"}}}
        )
        is None
    )
    assert (
        first_handler(
            {
                "callback_query": {
                    "id": "tap",
                    "chat_instance": "private",
                    "from": {"id": 101, "first_name": "Synthetic", "is_bot": False},
                    "message": message,
                    "data": "upload:add:synthetic",
                }
            }
        )
        is bot.on_torrent_upload_choice
    )


@async_test
async def test_confirmation_adds_exact_metadata_once_and_watches(bot, upload):
    ctx = upload.ctx
    card, confirm, _ = await prompt(bot, ctx)
    assert "Example.TORRENT" in card.text
    ctx.bot.get_file.assert_not_called()
    upload.add.assert_not_called()

    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await finish(bot, ctx)
    ctx.bot.get_file.assert_awaited_once_with("telegram-file-id")
    upload.download.assert_awaited_once()
    upload.add.assert_called_once_with(METAINFO)
    assert "Added to downloads" in card.text
    assert bot.link_hash(card.markup.inline_keyboard[0][0].callback_data) == HASH
    assert all(call.kwargs["hashes"] == HASH for call in bot.qbit_torrents_info_sync.call_args_list)
    ctx.application.bot_data["monitoring"].subscribe.assert_awaited_once_with(
        101, 303, HASH, upload.added["name"]
    )


@async_test
async def test_duplicate_is_reported_without_uploading_again(bot, upload):
    ctx = upload.ctx
    bot.qbit_torrents_info_sync.side_effect = None
    bot.qbit_torrents_info_sync.return_value = [upload.added]
    card, confirm, _ = await prompt(bot, ctx)
    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await finish(bot, ctx)
    assert "Already in downloads" in card.text
    upload.add.assert_not_called()


@async_test
async def test_cancel_and_replaced_confirmation_never_fetch_a_file(bot, upload):
    ctx = upload.ctx
    old, old_confirm, _ = await prompt(bot, ctx)
    card, confirm, cancel = await prompt(bot, ctx, attachment("New.torrent"))
    await bot.on_torrent_upload_choice(event(old, old_confirm), ctx)
    assert "expired" in old.sent[-1]["text"]
    await bot.on_torrent_upload_choice(event(card, cancel), ctx)
    assert "cancelled" in card.text
    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await finish(bot, ctx)
    ctx.bot.get_file.assert_not_called()
    upload.add.assert_not_called()


@async_test
async def test_upload_is_private_allowlisted_and_bound_to_original_prompt(bot, upload):
    ctx = upload.ctx
    document = attachment()
    await bot.on_torrent_document(event(document, user=999), ctx)
    await bot.on_torrent_document(event(document, chat_type="group"), ctx)
    assert not document.sent
    card, confirm, _ = await prompt(bot, ctx, document)

    for attempted in (
        event(card, confirm, user=999),
        event(card, confirm, user=202),
        event(card, confirm, chat=404),
        event(Message(message_id=55), confirm),
        event(card, confirm, chat_type="group"),
    ):
        await bot.on_torrent_upload_choice(attempted, ctx)
    assert "torrent_upload" in ctx.user_data
    ctx.user_data["torrent_upload"]["expires"] = 0
    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await finish(bot, ctx)
    ctx.bot.get_file.assert_not_called()
    upload.add.assert_not_called()


@async_test
async def test_oversize_document_never_gets_a_confirmation(bot, upload):
    ctx = upload.ctx
    document = attachment(size=bot.TORRENT_FETCH_MAX_BYTES + 1)
    await bot.on_torrent_document(event(document), ctx)
    assert "exceeds" in document.sent[-1]["text"]
    assert "torrent_upload" not in ctx.user_data
    ctx.bot.get_file.assert_not_called()


@pytest.mark.parametrize(
    ("reported_size", "data", "error", "download_calls"),
    [
        (1000, METAINFO, "exceeds", 0),
        (None, METAINFO, "Could not retrieve", 0),
        (10, b"0" * 1000, "exceeds", 1),
        (10, b"invalid", "valid .torrent metadata", 1),
        (10, NetworkError("synthetic private diagnostic"), "Could not retrieve", 1),
    ],
)
@async_test
async def test_upload_rejects_unusable_files(
    bot, upload, monkeypatch, reported_size, data, error, download_calls
):
    ctx = upload.ctx
    monkeypatch.setattr(bot, "TORRENT_FETCH_MAX_BYTES", 500)
    upload.file.file_size = reported_size
    if isinstance(data, Exception):
        upload.download.side_effect = data
    else:
        upload.download.return_value = bytearray(data)
    card, confirm, _ = await prompt(bot, ctx, attachment(size=None))
    await bot.on_torrent_upload_choice(event(card, confirm), ctx)
    await finish(bot, ctx)
    assert error in card.text
    assert "synthetic private diagnostic" not in card.text
    assert upload.download.await_count == download_calls
    upload.add.assert_not_called()
