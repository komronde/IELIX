import html
import logging
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from backend import Backend, BackendError, get_backend
from config import get_settings

log = logging.getLogger("ielix.bot")
router = Router(name="ielix")
router.message.filter(F.chat.type == "private")

PLAN_EMOJI = {"start": "🌱", "pro": "🚀", "vip": "👑"}


def backend() -> Backend:
    return get_backend()


def open_app_markup(extra: list[list[InlineKeyboardButton]] | None = None) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="🎓 Open IELIX", web_app=WebAppInfo(url=get_settings().miniapp_url))]]
    rows += extra or []
    return InlineKeyboardMarkup(inline_keyboard=rows)


def home_markup() -> InlineKeyboardMarkup:
    return open_app_markup(
        [
            [
                InlineKeyboardButton(text="⭐ Plans", callback_data="plans"),
                InlineKeyboardButton(text="📊 My status", callback_data="status"),
            ]
        ]
    )


def fmt_left(seconds: int) -> str:
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{max(minutes, 1)}m"


def fmt_date(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%d %b %Y, %H:%M UTC")


def status_text(data: dict) -> str:
    access = data["access"]
    name = html.escape(data.get("full_name") or "there")
    lines = [f"📊 <b>Your IELIX status</b>, {name}", ""]
    state = access["state"]
    if state == "none":
        if access["trial_available"]:
            lines.append("No active plan. 🎁 Your <b>free 24-hour trial</b> is available — open the app to start it.")
        else:
            lines.append("No active plan. Your free trial has been used. Choose a plan to keep practising.")
    else:
        label = "Free trial" if state == "trial" else f"{state.upper()} plan"
        ends = access.get("paid_until") or access["expires_at"]
        lines.append(f"✅ <b>{label}</b> · ends {fmt_date(ends)} ({fmt_left(access['seconds_left'])} left in this period)")
        lines.append("")
        for module, limit in access["limits"].items():
            used = access["used"].get(module, 0)
            lines.append(f"• {module.title()}: {used}/{'∞' if limit is None else limit}")
    if data.get("target_band"):
        lines.append("")
        lines.append(f"🎯 Target band: <b>{data['target_band']}</b>")
    return "\n".join(lines)


async def _register(message: Message) -> None:
    user = message.from_user
    if user is None:
        return
    try:
        await backend().register(user.id, user.username, user.first_name, user.last_name, user.language_code)
    except BackendError as exc:
        log.warning("Could not register user %s: %s", user.id, exc)


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject) -> None:
    await _register(message)
    name = html.escape(message.from_user.first_name) if message.from_user else "there"
    if command.args == "plans":
        await send_plans(message)
        return
    await message.answer(
        f"👋 Welcome to <b>IELIX</b>, {name}!\n\n"
        "Your AI-powered IELTS coach inside Telegram:\n"
        "✍️ Writing Task 1 &amp; 2 evaluation with band scores\n"
        "🎤 Speaking practice with pronunciation feedback\n"
        "📖 Reading and 🎧 Listening practice tests\n"
        "📈 Progress tracking toward your target band\n\n"
        "🎁 New here? Open the app to activate your <b>one-time free 24-hour trial</b>.",
        reply_markup=home_markup(),
    )


@router.message(Command("app"))
async def cmd_app(message: Message) -> None:
    await message.answer("Tap below to start practising 👇", reply_markup=open_app_markup())


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "<b>IELIX commands</b>\n"
        "/app — open the Mini App\n"
        "/plans — Start, Pro and VIP plans (pay with Telegram Stars ⭐)\n"
        "/status — your plan, trial and usage\n"
        "/paysupport — payment help\n",
        reply_markup=open_app_markup(),
    )


@router.message(Command("paysupport"))
async def cmd_paysupport(message: Message) -> None:
    contact = get_settings().support_username.lstrip("@")
    where = f"Write to @{contact}" if contact else "Reply to this chat with your question"
    await message.answer(
        "💳 <b>Payment support</b>\n"
        f"{where} and include the date of your purchase and the plan. "
        "Purchases are made with Telegram Stars; if something went wrong, we will fix or refund it."
    )


async def _status(telegram_id: int) -> str:
    try:
        return status_text(await backend().status(telegram_id))
    except BackendError as exc:
        if exc.code == "user_not_found":
            return "Open the app once to create your profile: tap /app."
        log.error("status failed: %s", exc)
        return "Service is temporarily unavailable. Please try again in a minute."


@router.message(Command("status"))
async def cmd_status(message: Message) -> None:
    if message.from_user:
        await message.answer(await _status(message.from_user.id), reply_markup=open_app_markup())


@router.callback_query(F.data == "status")
async def cb_status(query: CallbackQuery) -> None:
    await query.answer()
    if isinstance(query.message, Message):
        await query.message.answer(await _status(query.from_user.id), reply_markup=open_app_markup())


async def send_plans(message: Message) -> None:
    try:
        plans = await backend().plans()
    except BackendError as exc:
        log.error("plans failed: %s", exc)
        await message.answer("Service is temporarily unavailable. Please try again in a minute.")
        return
    lines = ["⭐ <b>IELIX plans</b> — paid with Telegram Stars", ""]
    builder = InlineKeyboardBuilder()
    for p in plans:
        emoji = PLAN_EMOJI.get(p["code"], "•")
        lines.append(f"{emoji} <b>{p['name']}</b> — {p['stars']} ⭐ / {p['days']} days")
        lines += [f"   ▫️ {h}" for h in p["highlights"]]
        lines.append("")
        builder.button(text=f"{emoji} {p['name']} · {p['stars']} ⭐", callback_data=f"buy:{p['code']}")
    builder.adjust(1)
    await message.answer("\n".join(lines), reply_markup=builder.as_markup())


@router.message(Command("plans"))
async def cmd_plans(message: Message) -> None:
    await send_plans(message)


@router.callback_query(F.data == "plans")
async def cb_plans(query: CallbackQuery) -> None:
    await query.answer()
    if isinstance(query.message, Message):
        await send_plans(query.message)


@router.callback_query(F.data.startswith("buy:"))
async def cb_buy(query: CallbackQuery) -> None:
    plan = (query.data or "").split(":", 1)[1]
    if plan not in PLAN_EMOJI:
        await query.answer("Unknown plan", show_alert=True)
        return
    try:
        invoice = await backend().create_invoice(query.from_user.id, plan)
    except BackendError as exc:
        if exc.code == "user_not_found":
            await query.answer("Send /start first to create your profile.", show_alert=True)
        else:
            log.error("invoice failed: %s", exc)
            await query.answer("Could not create the invoice. Try again shortly.", show_alert=True)
        return
    await query.answer()
    pay = InlineKeyboardBuilder()
    pay.button(text=f"Pay {invoice['stars']} ⭐", pay=True)
    await query.bot.send_invoice(  # type: ignore[union-attr]
        chat_id=query.from_user.id,
        title=invoice["title"],
        description=invoice["description"],
        payload=invoice["payload"],
        currency="XTR",
        prices=[LabeledPrice(label=invoice["title"], amount=invoice["stars"])],
        reply_markup=pay.as_markup(),
    )


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    try:
        await backend().validate_payment(
            query.invoice_payload, query.from_user.id, query.total_amount, query.currency
        )
    except BackendError as exc:
        log.warning("pre-checkout rejected for %s: %s", query.from_user.id, exc)
        reason = "This invoice is no longer valid. Please request a new one with /plans."
        if exc.retryable:
            reason = "Payments are temporarily unavailable. Please try again in a minute."
        await query.answer(ok=False, error_message=reason)
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_successful_payment(message: Message) -> None:
    payment = message.successful_payment
    if payment is None or message.from_user is None:
        return
    try:
        result = await backend().confirm_payment(
            payment.invoice_payload,
            message.from_user.id,
            payment.total_amount,
            payment.currency,
            payment.telegram_payment_charge_id,
            payment.provider_payment_charge_id,
        )
    except BackendError as exc:
        # The Stars were charged but activation failed: log everything needed for manual recovery.
        log.critical(
            "PAYMENT NOT ACTIVATED user=%s payload=%s charge=%s error=%s",
            message.from_user.id, payment.invoice_payload, payment.telegram_payment_charge_id, exc,
        )
        await message.answer(
            "⚠️ Your payment was received but activation is delayed. Please contact /paysupport and quote this "
            f"reference:\n<code>{html.escape(payment.telegram_payment_charge_id)}</code>"
        )
        return
    await message.answer(
        f"🎉 <b>Payment successful!</b>\n"
        f"Your <b>{result['plan'].upper()}</b> plan is active until <b>{fmt_date(result['expires_at'])}</b>.\n\n"
        "Time to practise 👇",
        reply_markup=open_app_markup(),
    )


@router.message()
async def fallback(message: Message) -> None:
    await message.answer("Use the button below to practise IELTS, or /help to see commands.", reply_markup=open_app_markup())
