from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from loguru import logger

from ..config import BOT_CONFIG_PROXY, get_bot_config


async def get_response_message_and_keyboard(bot) -> tuple[str, InlineKeyboardMarkup | None]:
    """Get response message text and keyboard from config"""
    config = get_bot_config()
    if config is None:
        return "", None
    
    bot_config = config.bot_config
    start_message = bot_config.get("start_message", "")
    button_text = bot_config.get("button_text")
    button_url = bot_config.get("button_url")
    
    # Get bot username for button URL
    bot_info = await bot.get_me()
    bot_username = bot_info.username or bot_info.first_name
    
    # Create inline keyboard with button
    keyboard = None
    if button_text and button_url:
        full_url = button_url + bot_username
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[[
                InlineKeyboardButton(text=button_text, url=full_url)
            ]]
        )
    
    return start_message, keyboard


@BOT_CONFIG_PROXY.dp.message(Command("start"))
async def start_handler(message: Message):
    logger.info(f"Start handler called for chat: {message.chat.id}")
    # """Handle /start command"""
    config = get_bot_config()
    if config is None:
        return
    
    user_id = message.from_user.id
    username = message.from_user.username
    
    # Get bot info dynamically
    bot = message.bot
    bot_info = await bot.get_me()
    bot_username = bot_info.username or bot_info.first_name
    
    logger.info(f"User {user_id} started bot @{bot_username}")
    
    # Get response message and keyboard
    start_message, keyboard = await get_response_message_and_keyboard(bot)
    
    # Send response to user
    await message.answer(text=start_message, reply_markup=keyboard)
    
    # Send user ID to channel
    global_config = config.global_config
    channel_id = global_config.get("log_channel_id")
    if channel_id:
        try:
            await bot.send_message(
                chat_id=channel_id,
                text=f"Пользователь с ID {user_id} (@{username}) нажал start в боте @{bot_username}"
            )
            logger.info(f"Sent user ID {user_id} to channel {channel_id}")
        except Exception as e:
            logger.error(f"Failed to send message to channel: {e}")


@BOT_CONFIG_PROXY.dp.message()
async def all_messages_handler(message: Message):
    """Handle all messages (except /start which is handled separately)"""
    config = get_bot_config()
    if config is None:
        return
    
    # Skip if it's a command (handled by other handlers)
    if message.text and message.text.startswith('/'):
        return
    
    user_id = message.from_user.id
    username = message.from_user.username
    
    bot = message.bot
    bot_info = await bot.get_me()
    bot_username = bot_info.username or bot_info.first_name
    
    logger.info(f"User {user_id} sent message to bot @{bot_username}")
    
    global_config = config.global_config
    channel_id = global_config.get("log_channel_id")
    
    # Forward message to channel
    if channel_id:
        try:
            await bot.forward_message(
                chat_id=channel_id,
                from_chat_id=message.chat.id,
                message_id=message.message_id
            )
            logger.info(f"Forwarded message from user {user_id} to channel {channel_id}")
        except Exception as e:
            logger.error(f"Failed to forward message to channel: {e}")
    
    # Send response message to user (same as /start)
    start_message, keyboard = await get_response_message_and_keyboard(bot)
    await message.answer(text=start_message, reply_markup=keyboard)
