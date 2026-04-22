# Telegram Group Message Copier with Metadata

This script (`script.py`) is a Telegram automation tool built with [Telethon](https://github.com/LonamiWebs/Telethon). It copies messages from a source Telegram group or channel to a target group/channel, while preserving and displaying metadata such as sender information and the original timestamp.

## Features
- **Copies all messages** (text and media) from a source group/channel to a target group/channel.
- **Preserves sender and timestamp**: Each forwarded message includes a header with the sender's name, username, and the original message date/time (in UTC).
- **Handles media and links**: Sends media files with captions and handles web page previews appropriately.
- **Progress tracking**: Saves progress to `progress.json` so it can resume from where it left off if interrupted.
- **Flood wait handling**: Automatically waits and resumes if Telegram rate limits are hit.
- **Error handling**: Skips problematic messages and continues processing.

## How It Works
1. **Setup**: Configure your Telegram API credentials and the source/target group URLs in the script.
2. **Progress Management**: The script loads the last processed message ID and count from `progress.json`.
3. **Message Processing**:
    - Iterates through all messages in the source group, starting from the last processed message.
    - For each message, fetches sender info and builds a header with sender and timestamp.
    - Sends the message (with media if present) to the target group, prepending the header.
    - Saves progress every 10 messages.
4. **Flood Waits**: If Telegram imposes a flood wait, the script pauses for the required time and resumes automatically.
5. **Completion**: When all messages are copied, the script prints a completion message.

## Usage
- Install dependencies: `pip install telethon`
- Edit `script.py` to set your `api_id`, `api_hash`, `source_group`, and `target_group`.
- Run the script: `python script.py`
- The script will print progress and handle interruptions gracefully.

## Notes
- You must have access to both the source and target groups/channels.
- The script does **not** use Telegram's native forwarding, so the messages appear as new posts but with original metadata in the header.
- Media files are sent with captions; links are handled as text with previews.
- Progress is saved in `progress.json` in the script directory.

---
