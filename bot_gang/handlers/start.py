from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from loguru import logger

from ..config import BOT_CONFIG_PROXY, BOT_CONFIG


@BOT_CONFIG_PROXY.dp.message(Command("start"))
async def start_handler(message: Message):
    # """Handle /start command"""
    # if BOT_CONFIG is None:
    #     return
    
    user_id = message.from_user.id
    username = message.from_user.username
    
    # Get bot info dynamically
    bot = message.bot
    bot_info = await bot.get_me()
    bot_username = bot_info.username or bot_info.first_name
    
    logger.info(f"User {user_id} started bot @{bot_username}")
    
    # # Get config values with defaults
    # bot_config = BOT_CONFIG.bot_config
    # global_config = BOT_CONFIG.global_config
    
    # start_message = bot_config.get("start_message", "")
    # button_text = bot_config.get("button_text")
    # button_url = bot_config.get("button_url")

    start_message = "Добро пожаловать!"
    button_text = "Передать показания"
    button_url = "https://t.me/smart_metering_bot?start=mail_"
    
    # Create inline keyboard with button
    keyboard = None
    if button_text and button_url:
        full_url = button_url + bot_username
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[[
                InlineKeyboardButton(text=button_text, url=full_url)
            ]]
        )
    
    # Send response to user
    await message.answer(text=start_message, reply_markup=keyboard)
    
    # Send user ID to channel
    # channel_id = global_config.get("log_channel_id")
    channel_id = -5232633010
    if channel_id:
        try:
            await bot.send_message(
                chat_id=channel_id,
                text=f"Пользователь с ID {user_id} (@{username}) нажал start в боте @{bot_username}"
            )
            logger.info(f"Sent user ID {user_id} to channel {channel_id}")
        except Exception as e:
            logger.error(f"Failed to send message to channel: {e}")
