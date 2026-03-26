# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Script to bulk-download all videos from a specific Telegram channel using the Telegram API via Telethon. The channel contains public-domain videos from an old series that are hard to find elsewhere.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env  # then fill in API_ID, API_HASH, and CHANNEL
```

API credentials are obtained from https://my.telegram.org -> "API development tools". On first run, Telethon will prompt for phone number and login code to create a session file.

## Running

```bash
python download.py
```

Videos are saved to `downloads/`. Already-downloaded files are skipped automatically.

## Architecture

Single-script project (`download.py`):
- Uses Telethon's `iter_messages` to iterate all messages in the channel
- Filters for video messages (documents with duration attribute or `.video`)
- Downloads with progress callback, skipping files that already exist on disk

## Key Config (via .env)

- `TELEGRAM_API_ID` / `TELEGRAM_API_HASH`: Telegram API credentials
- `TELEGRAM_CHANNEL`: channel username or invite link

## Files to never commit

- `.env` — contains API secrets
- `*.session` — Telethon session files (contain auth tokens)
- `downloads/` — video files
