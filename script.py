from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.types import MessageMediaWebPage
from datetime import timezone
import asyncio
import json
import os

api_id = "your app id"
api_hash = "your app hash"

source_group = "your source group link"
target_group = "your target group link"

PROGRESS_FILE = "progress.json"
BASE_DELAY = 1.5

client = TelegramClient("session", api_id, api_hash)


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {"last_id": 0, "processed": 0}


def save_progress(data):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(data, f)


def build_header(message, sender):
    date = message.date.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    if sender:
        if hasattr(sender, "first_name"):
            name = " ".join(filter(None, [sender.first_name, sender.last_name]))
            username = f"@{sender.username}" if sender.username else "no username"
        else:
            name = sender.title
            username = f"@{sender.username}" if sender.username else "no username"
    else:
        name = "Unknown"
        username = ""

    sender_str = f"{name} ({username})" if username else name
    return f"👤 {sender_str}\n📅 {date}\n{'─' * 28}\n"


async def send_with_metadata(target, message, header):
    caption_with_header = header + (message.text or "")

    # Links (shared URLs) are stored as MessageMediaWebPage — send as text, not file
    is_link = isinstance(message.media, MessageMediaWebPage)

    if message.media and not is_link:
        try:
            # Pass the full message object — Telethon resolves the correct InputMedia from it
            await client.send_file(
                target,
                file=message,           # <-- message, not message.media
                caption=caption_with_header,
                force_document=False,
            )
        except Exception as e:
            print(f"\n⚠️  Skipping media on message {message.id} — transfer failed ({type(e).__name__}: {e})")
    else:
        # Plain text or a link (web preview) — send as a text message
        if caption_with_header.strip():
            await client.send_message(target, caption_with_header, link_preview=not is_link)


async def main():
    await client.start()

    source = await client.get_entity(source_group)
    target = await client.get_entity(target_group)

    progress = load_progress()
    last_id = progress["last_id"]
    processed = progress["processed"]

    total = await client.get_messages(source, limit=0)
    total_count = total.total

    print(f"Total messages: {total_count}")
    print(f"Resuming from ID: {last_id}")

    async for message in client.iter_messages(source, min_id=last_id, reverse=True):
        try:
            if message.text or message.media:
                try:
                    sender = await message.get_sender()
                except Exception:
                    sender = None

                header = build_header(message, sender)
                await send_with_metadata(target, message, header)

            last_id = message.id
            processed += 1

            if processed % 10 == 0:
                save_progress({"last_id": last_id, "processed": processed})

            percent = (processed / total_count) * 100
            print(f"Processed: {processed} / {total_count} ({percent:.2f}%)", end="\r")

            await asyncio.sleep(BASE_DELAY)

        except FloodWaitError as e:
            print(f"\n⚠️ Flood wait: sleeping {e.seconds} seconds")
            await asyncio.sleep(e.seconds + 5)

        except Exception as e:
            print(f"\n❌ Error on message {message.id}: {e} — skipping")
            await asyncio.sleep(BASE_DELAY)

    save_progress({"last_id": last_id, "processed": processed})
    print("\n✅ Done!")


asyncio.run(main())