import time
import sys
from config import CONFIG
from helpers import format_filename, update_cache
from requestHelper import download_mp4, fetch_data

# --- Constants ---
BATCH_MIN_DELAY = 0.5
BATCH_TARGET_CYCLE_TIME = 1.5

# --- UI Primitives ---
WIDTH = 48

def _banner():
    print(f"\n{'─' * WIDTH}")
    print(f"  Medal.tv Bulk Downloader  ·  by Junyu")
    print(f"{'─' * WIDTH}\n")

def _section(label: str):
    """Print a subtle section divider with a label."""
    pad = (WIDTH - len(label) - 2) // 2
    print(f"\n{'·' * pad} {label} {'·' * pad}")

def _status(icon: str, msg: str, detail: str = ""):
    """Single-line status with optional muted detail."""
    line = f"  {icon}  {msg}"
    if detail:
        line += f"  ({detail})"
    print(line)

def _progress_bar(current: int, total: int, width: int = 20) -> str:
    """Return a compact ASCII progress bar string. Falls back gracefully if total is 0."""
    if total == 0:
        return f"[{'─' * width}]  --"
    filled = int(width * current / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * current / total)
    return f"[{bar}]  {pct:>3}%"

def _summary_row(label: str, value: str):
    dots = "." * (WIDTH - len(label) - len(value) - 2)
    print(f"  {label} {dots} {value}")

# --- Core Logic ---

def _should_stop(max_clips: int, total_downloaded: int) -> bool:
    return 0 < max_clips <= total_downloaded

def _is_valid_item(item: dict) -> bool:
    return all(key in item for key in ("contentUrl", "publishedAt", "contentId"))

def _process_item(item: dict, content_ids: set, total_downloaded: int, max_clips: int) -> int:
    content_id = item.get("contentId")
    title = item.get("contentTitle", "Untitled")
    short_title = title[:34] + "…" if len(title) > 35 else title

    if content_id in content_ids:
        _status("·", f"Skip   {short_title}", "duplicate")
        return total_downloaded

    if not _is_valid_item(item):
        _status("!", f"Skip   {short_title}", "missing metadata")
        return total_downloaded

    try:
        progress = _progress_bar(total_downloaded, max_clips) if max_clips > 0 else ""
        print(f"  ↓  {short_title:<36}{progress}")
        filename = format_filename(title, item["publishedAt"])
        download_mp4(item["contentUrl"], filename)
        content_ids.add(content_id)
        update_cache(content_id)
        total_downloaded += 1

    except Exception as e:
        _status("!", f"Error  {short_title}", str(e))

    return total_downloaded

def _rate_limit(batch_start_time: float) -> None:
    elapsed = time.time() - batch_start_time
    delay = max(BATCH_MIN_DELAY, BATCH_TARGET_CYCLE_TIME - elapsed)
    print(f"\n  ⏸  Cooling down  {delay:.1f}s\n")
    time.sleep(delay)


# --- Entry Point ---

def main() -> None:
    _banner()

    offset = 0
    total_downloaded = 0
    batch_num = 0
    max_clips = CONFIG["MAX_CLIPS"]
    content_ids = CONFIG["CONTENT_IDS"]

    limit_str = str(max_clips) if max_clips > 0 else "unlimited"
    _status("◈", f"Limit: {limit_str}  ·  Cached: {len(content_ids)}")
    print()

    while True:
        batch_num += 1
        _section(f"Batch {batch_num}  ·  offset {offset}")

        try:
            items = fetch_data(offset)
        except Exception as e:
            _status("✗", f"Fetch failed: {e}")
            break

        if not items:
            print(f"\n  ✓  No more clips found.\n")
            break

        batch_start_time = time.time()

        for item in items:
            if _should_stop(max_clips, total_downloaded):
                print(f"\n  ✓  Reached limit of {max_clips}.\n")
                return
            total_downloaded = _process_item(item, content_ids, total_downloaded, max_clips)

        _status("✓", f"Batch done  ·  session total: {total_downloaded}")
        _rate_limit(batch_start_time)
        offset += len(items)

    print(f"{'─' * WIDTH}")
    _summary_row("Session downloads", str(total_downloaded))
    _summary_row("Final offset", str(offset))
    print(f"{'─' * WIDTH}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  ⊘  Interrupted. Exiting safely.\n")
        sys.exit(0)
