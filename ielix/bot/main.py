import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, MenuButtonWebApp, WebAppInfo

from backend import get_backend
from config import get_settings

settings = get_settings()
logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("ielix.bot")


async def main() -> None:
    from handlers import router

    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Welcome & open IELIX"),
            BotCommand(command="app", description="Open the Mini App"),
            BotCommand(command="plans", description="Start, Pro & VIP plans"),
            BotCommand(command="status", description="My plan and usage"),
            BotCommand(command="help", description="Help"),
            BotCommand(command="paysupport", description="Payment support"),
        ]
    )
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(text="Open IELIX", web_app=WebAppInfo(url=settings.miniapp_url))
    )
    me = await bot.get_me()
    log.info("IELIX bot started as @%s", me.username)
    try:
        await bot.delete_webhook(drop_pending_updates=False)
        # resolve_used_update_types() includes pre_checkout_query, which is mandatory for Stars payments.
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await get_backend().close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
