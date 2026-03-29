import os
import re
import asyncio
import logging
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.types import MessageMediaDocument, PeerChannel

load_dotenv()

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
CHANNEL = os.environ.get("TELEGRAM_CHANNEL")
CHANNEL_ID = os.environ.get("TELEGRAM_CHANNEL_ID")
DOWNLOAD_DIR = Path("downloads")
LOG_DIR = Path("logs")

# Setup logging to both console and file
LOG_DIR.mkdir(exist_ok=True)
log_filename = LOG_DIR / f"download_{datetime.now():%Y%m%d_%H%M%S}.log"

logger = logging.getLogger("download")
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(log_filename, encoding="utf-8")
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
logger.addHandler(file_handler)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(console_handler)


VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"}


def is_video(message):
    if not message.media:
        return False
    if isinstance(message.media, MessageMediaDocument):
        for attr in message.media.document.attributes:
            if hasattr(attr, "duration"):
                return True
        # Check filename extension for videos uploaded as generic documents
        if message.file and message.file.name:
            if Path(message.file.name).suffix.lower() in VIDEO_EXTENSIONS:
                return True
    return message.video is not None


def sanitize_filename(name):
    """Remove or replace characters not allowed in filenames."""
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = name.strip(". ")
    return name


def extract_title(text):
    """Extract the video title from the message text (line before 'Sinopsis:')."""
    if not text:
        return None
    # Split by "Sinopsis:" and take everything before it
    parts = text.split("Sinopsis:")
    if len(parts) < 2:
        return None
    # The title is the last non-empty line before "Sinopsis:"
    lines = [line.strip() for line in parts[0].strip().splitlines() if line.strip()]
    if not lines:
        return None
    # The title is the last line (closest to "Sinopsis:")
    return lines[-1].rstrip(".")


def progress_callback(current, total):
    pct = current * 100 / total
    print(f"\r  Progress: {pct:.1f}%", end="", flush=True)


async def main():
    DOWNLOAD_DIR.mkdir(exist_ok=True)

    client = TelegramClient("session", API_ID, API_HASH)
    await client.start()

    if CHANNEL_ID:
        channel = await client.get_entity(PeerChannel(int(CHANNEL_ID)))
    elif CHANNEL:
        channel = await client.get_entity(CHANNEL)
    else:
        raise ValueError("Set TELEGRAM_CHANNEL or TELEGRAM_CHANNEL_ID in .env")
    logger.info(f"Channel: {channel.title}")
    logger.info(f"Log file: {log_filename}")

    downloaded = 0
    async for message in client.iter_messages(channel):
        if not is_video(message):
            continue

        # Determine file extension from the original file
        ext = ".mp4"
        if message.file and message.file.name:
            orig_ext = Path(message.file.name).suffix
            if orig_ext:
                ext = orig_ext

        # Try to extract title from message text
        title = extract_title(message.raw_text)
        clean_title = sanitize_filename(title) if title else ""
        if clean_title:
            # Avoid double extension if title already ends with the extension
            if not clean_title.lower().endswith(ext.lower()):
                clean_title += ext
            filename = clean_title
        elif message.file and message.file.name:
            filename = message.file.name
        else:
            filename = f"video_{message.id}{ext}"
        logger.debug(f"msg_id={message.id} raw_text={message.raw_text!r} -> filename={filename}")

        filepath = DOWNLOAD_DIR / filename

        if filepath.exists():
            logger.info(f"Already exists, skipping: {filename}")
            continue

        logger.info(f"Downloading: {filename}")
        await message.download_media(file=str(filepath), progress_callback=progress_callback)
        print()  # newline after progress bar
        downloaded += 1

    logger.info(f"Download complete. {downloaded} videos downloaded.")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
