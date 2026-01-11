from dataclasses import dataclass
from typing import Optional, Callable, Any
from aiogram import Bot, Dispatcher


@dataclass
class BotConfig:
    bot: Bot
    dp: Dispatcher
    bot_config: dict
    global_config: dict


# Create a proxy dispatcher that will be used for decorators at module level
# The actual dispatcher will be set later for each bot instance
class DispatcherProxy:
    """Proxy for Dispatcher that allows decorators at module level"""
    def __init__(self):
        self._dp: Optional[Dispatcher] = None
        self._registered_handlers: list[tuple[Callable, tuple, dict]] = []
    
    def set_dispatcher(self, dp: Dispatcher):
        """Set the actual dispatcher and register all handlers"""
        self._dp = dp
        # Register all handlers for this dispatcher
        for handler_func, args, kwargs in self._registered_handlers:
            dp.message.register(handler_func, *args, **kwargs)
    
    def message(self, *args, **kwargs):
        """Proxy for dp.message() decorator"""
        def decorator(func):
            # Always save handler for registration with each new dispatcher
            self._registered_handlers.append((func, args, kwargs))
            # If dp is already set, register immediately
            if self._dp is not None:
                self._dp.message.register(func, *args, **kwargs)
            return func
        return decorator


# Global config object that will be set for each bot instance
BOT_CONFIG: Optional[BotConfig] = None

# Create proxy dispatcher for module-level decorators
_dp_proxy = DispatcherProxy()

# Make BOT_CONFIG.dp available for decorators
class _BotConfigProxy:
    @property
    def dp(self):
        return _dp_proxy

BOT_CONFIG_PROXY = _BotConfigProxy()
