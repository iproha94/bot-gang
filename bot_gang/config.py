from contextvars import ContextVar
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


# Create proxy dispatcher for module-level decorators
_dp_proxy = DispatcherProxy()

# Context variable for bot config - each bot instance will have its own context
_bot_config_var: ContextVar[Optional[BotConfig]] = ContextVar('bot_config', default=None)

def get_bot_config() -> Optional[BotConfig]:
    """Get bot config from current context"""
    return _bot_config_var.get()

def set_bot_config(config: Optional[BotConfig]):
    """Set bot config in current context"""
    _bot_config_var.set(config)

# Backward compatibility: property that reads from context
class _BotConfigProxy:
    @property
    def dp(self):
        return _dp_proxy
    
    @property
    def bot_config(self):
        return get_bot_config()

BOT_CONFIG_PROXY = _BotConfigProxy()

# For backward compatibility, create a property-like accessor
class _BotConfigAccessor:
    """Accessor for BOT_CONFIG that reads from context"""
    def __getattr__(self, name):
        config = get_bot_config()
        if config is None:
            raise AttributeError(f"BOT_CONFIG is None, cannot access attribute '{name}'")
        return getattr(config, name)
    
    def __bool__(self):
        return get_bot_config() is not None
    
    def __eq__(self, other):
        config = get_bot_config()
        if other is None:
            return config is None
        return config == other
    
    def __ne__(self, other):
        return not self.__eq__(other)
    
    def __repr__(self):
        config = get_bot_config()
        if config is None:
            return "BOT_CONFIG(None)"
        return f"BOT_CONFIG({config})"

# Create singleton instance for backward compatibility
# Note: Use get_bot_config() for explicit access, or check with "if BOT_CONFIG:" instead of "if BOT_CONFIG is None:"
BOT_CONFIG = _BotConfigAccessor()
