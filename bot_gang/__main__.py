import asyncio
from pathlib import Path

import tomli
from loguru import logger
from aiogram import Bot, Dispatcher

from .config import BotConfig, set_bot_config, _dp_proxy
# Import handlers to activate decorators
from . import handlers

logger.add("logs/bot-gang.log", enqueue=True, level="INFO")


def load_config():
    """Load configuration from config.toml"""
    config_path = Path(__file__).parent.parent / "config.toml"
    with open(config_path, "rb") as f:
        config = tomli.load(f)
    
    global_config = config.get("global", {})
    bots = config.get("bots", [])
    
    if not bots:
        raise ValueError("No bots configured in config.toml")
    
    # Apply defaults from global_config
    for bot_config in bots:
        if "start_message" not in bot_config:
            bot_config["start_message"] = global_config.get("start_message", "")
        if "button_text" not in bot_config:
            bot_config["button_text"] = global_config.get("button_text")
        if "button_url" not in bot_config:
            bot_config["button_url"] = global_config.get("button_url")
    
    return global_config, bots


async def run_bot(bot_config: dict, global_config: dict):
    """Run single bot instance"""
    bot = Bot(token=bot_config["token"])
    dp = Dispatcher()
    
    # Set dispatcher in proxy before handlers are registered
    _dp_proxy.set_dispatcher(dp)
    
    # Set config in context for this bot instance
    config = BotConfig(
        bot=bot,
        dp=dp,
        bot_config=bot_config,
        global_config=global_config
    )
    set_bot_config(config)
    
    logger.info(f"Starting bot with token: {bot_config['token'][:10]}...")
    
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Error in bot: {e}")
        raise
    finally:
        await bot.session.close()
        set_bot_config(None)
        _dp_proxy.set_dispatcher(None)


async def main():
    """Main function to run all bots"""
    try:
        global_config, bots = load_config()
        logger.info(f"Loaded configuration for {len(bots)} bot(s)")
        
        # Run all bots concurrently
        tasks = [run_bot(bot_config, global_config) for bot_config in bots]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check for errors
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Bot {i+1} failed: {result}")
    except KeyboardInterrupt:
        logger.info("All bots stopped")
    except Exception as e:
        logger.error(f"Error occurred: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
