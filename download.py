import os
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.types import MessageMediaDocument

load_dotenv()

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
CHANNEL = os.environ["TELEGRAM_CHANNEL"]
DOWNLOAD_DIR = Path("downloads")


def is_video(message):
    if not message.media:
        return False
    if isinstance(message.media, MessageMediaDocument):
        for attr in message.media.document.attributes:
            if hasattr(attr, "duration"):
                return True
    return message.video is not None


def progress_callback(current, total):
    pct = current * 100 / total
    print(f"\r  Progress: {pct:.1f}%", end="", flush=True)


async def main():
    DOWNLOAD_DIR.mkdir(exist_ok=True)

    client = TelegramClient("session", API_ID, API_HASH)
    await client.start()

    channel = await client.get_entity(CHANNEL)
    print(f"Channel: {channel.title}")

    downloaded = 0
    async for message in client.iter_messages(channel):
        if not is_video(message):
            continue

        filename = None
        if message.file and message.file.name:
            filename = message.file.name
        else:
            ext = ".mp4"
            filename = f"video_{message.id}{ext}"

        filepath = DOWNLOAD_DIR / filename

        if filepath.exists():
            print(f"Already exists, skipping: {filename}")
            continue

        print(f"Downloading: {filename}")
        await message.download_media(file=str(filepath), progress_callback=progress_callback)
        print()  # newline after progress bar
        downloaded += 1

    print(f"\nDownload complete. {downloaded} videos downloaded.")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
