"""
Telegram bot stub - used when TELEGRAM_BOT_TOKEN is not configured
"""
import asyncio


async def run_bot():
    """Stub for Telegram bot when not configured"""
    print("Telegram bot not configured. Skipping...")
    # Keep the process alive
    while True:
        await asyncio.sleep(3600)
