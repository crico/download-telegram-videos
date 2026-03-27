"""
Rename video_*.mp4 files in downloads/ to their correct titles
by parsing the log files in logs/.

Usage:
    python rename_videos.py          # dry-run (shows what would be renamed)
    python rename_videos.py --apply  # actually rename the files
"""

import os
import re
import sys
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
LOG_DIR = Path("logs")


def sanitize_filename(name):
    """Remove or replace characters not allowed in filenames."""
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = name.strip(". ")
    return name


def extract_title_from_raw_text(raw_text):
    """Extract the video title from the raw_text field in log entries."""
    if not raw_text:
        return None
    # Handle both "Sinopsis:" and "Sinopsi:" variants
    parts = re.split(r"Sinopsi[s]?:", raw_text)
    if len(parts) < 2:
        return None
    lines = [line.strip() for line in parts[0].strip().splitlines() if line.strip()]
    if not lines:
        return None
    title = lines[-1].rstrip(".")
    return title


def extract_title_from_entry(raw_text):
    """Try extracting title via Sinopsi/Synopsis section first, fall back to raw_text as-is."""
    title = extract_title_from_raw_text(raw_text)
    if title:
        return title
    # No synopsis found — take only the first non-empty line as the title
    lines = [line.strip() for line in raw_text.strip().splitlines() if line.strip()]
    if lines:
        return lines[0].rstrip(".")
    return None


def parse_logs():
    """Parse all log files and build a mapping of msg_id -> correct title."""
    id_to_title = {}

    for log_file in sorted(LOG_DIR.glob("*.log")):
        with open(log_file, encoding="utf-8") as f:
            for line in f:
                # Match lines with filename=video_*.mp4
                match = re.search(
                    r"msg_id=(\d+)\s+raw_text=[\"'](.+?)[\"']\s*->\s*filename=video_\d+\.mp4",
                    line,
                )
                if not match:
                    continue

                msg_id = int(match.group(1))
                raw_text = match.group(2)

                # Unescape the raw_text (it's repr'd in the log with \n etc.)
                raw_text = raw_text.replace("\\n", "\n")

                title = extract_title_from_entry(raw_text)
                if title:
                    clean_title = sanitize_filename(title)
                    if clean_title:
                        id_to_title[msg_id] = clean_title

    return id_to_title


def main():
    apply = "--apply" in sys.argv

    if not DOWNLOAD_DIR.exists():
        print(f"Error: {DOWNLOAD_DIR} directory not found")
        sys.exit(1)
    if not LOG_DIR.exists():
        print(f"Error: {LOG_DIR} directory not found")
        sys.exit(1)

    # Build the mapping from logs
    id_to_title = parse_logs()
    print(f"Found {len(id_to_title)} title mappings in log files.\n")

    # Find video_*.mp4 files and build rename plan
    renames = []
    no_match = []

    for filepath in sorted(DOWNLOAD_DIR.glob("video_*.mp4")):
        match = re.match(r"video_(\d+)\.mp4", filepath.name)
        if not match:
            continue
        msg_id = int(match.group(1))

        if msg_id not in id_to_title:
            no_match.append(filepath.name)
            continue

        new_name = id_to_title[msg_id] + ".mp4"
        new_path = DOWNLOAD_DIR / new_name

        if new_path.exists():
            print(f"SKIP (target exists): {filepath.name} -> {new_name}")
            continue

        renames.append((filepath, new_path, filepath.name, new_name))

    # Show plan
    if renames:
        print(f"{'Will rename' if apply else 'Would rename'} {len(renames)} files:\n")
        for old_path, new_path, old_name, new_name in renames:
            print(f"  {old_name}")
            print(f"    -> {new_name}")
            if apply:
                os.rename(old_path, new_path)
        print()

    if no_match:
        print(f"No title found in logs for {len(no_match)} files:")
        for name in no_match:
            print(f"  {name}")
        print()

    if apply and renames:
        print(f"Done! Renamed {len(renames)} files.")
    elif not apply and renames:
        print("This was a dry run. Use --apply to actually rename the files.")
    elif not renames:
        print("Nothing to rename.")


if __name__ == "__main__":
    main()
