import logging
import asyncio
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    filters, ContextTypes
)
from telegram.error import TelegramError
from datetime import datetime
import os

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
TOKEN = "8943453635:AAFAxyCj7HXEdRmZ6UE9hrEF2fE8xYPXOtY"          # <-- tokenni shu yerga qo'ying
ADMIN_CONTACT = "@baymirzayevv_17"
MAX_WARNS = 4

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# warns saqlash: {chat_id: {user_id: count}}
warn_data: dict[int, dict[int, int]] = {}

# ─────────────────────────────────────────────
#  LANGUAGES
# ─────────────────────────────────────────────
LANGS: dict[str, dict[str, str]] = {
    "uz": {
        "welcome_bot":
            "👋 *Assalomu alaykum!*\n\n"
            "Beka Asistant botga xush kelibsiz! 🎉\n"
            "Quyidagi bo'limlardan birini tanlang:",
        "btn_guide":        "📖 Qo'llanma",
        "btn_add":          "➕ Botni guruhga qo'shish",
        "btn_lang":         "🌐 Til",
        "btn_admin":        "📞 Admin bilan bog'lanish",
        "guide_text":
            "📖 *Beka Asistant — To'liq Qo'llanma*\n\n"
            "*Guruh buyruqlari (faqat adminlar):*\n\n"
            "⚠️ `/warn @user` — foydalanuvchiga ogohlantirish berish (4 taga yetsa avtomatik kick)\n"
            "🔇 `/mute` — Reply qilingan xabarga 2 daqiqa mute\n"
            "🚫 `/ban` — Reply qilingan foydalanuvchini guruhdan haydalish\n"
            "✅ `/unban @user` — Foydalanuvchini unban qilish\n"
            "🗑 `/del` — Reply qilingan xabarni o'chirish\n\n"
            "*Barcha uchun:*\n\n"
            "📢 `@admins` — Adminlarni ogohlantirishga chaqirish\n\n"
            "*Avtomatik funksiyalar:*\n\n"
            "👋 Yangi a'zo guruhga qo'shilganda xush kelibsiz xabari yuboriladi\n"
            "🧹 Qo'shilish haqidagi tizim xabari o'chiriladi",
        "lang_choose":      "🌐 Tilni tanlang:",
        "lang_set":         "✅ Til o'rnatildi: O'zbek 🇺🇿",
        "admin_contact":    f"📞 Admin bilan bog'lanish:\n\n👤 {ADMIN_CONTACT}",
        "add_to_group":     "➕ Botni guruhga qo'shish uchun quyidagi tugmani bosing:",
        "warn_msg":         "⚠️ *{name}* ogohlantirish oldi! `{count}/{max}`\n\n_{reason}_",
        "warn_kick":        "🚫 *{name}* {max} ta ogohlantirish olganligi sababli guruhdan chiqarildi!",
        "ban_msg":          "🚫 *{name}* guruhdan haydaldi!",
        "unban_msg":        "✅ *{name}* unban qilindi!",
        "mute_msg":         "🔇 *{name}* 2 daqiqaga mute qilindi!",
        "del_msg":          "🗑 Xabar o'chirildi.",
        "not_admin":        "❌ Bu buyruq faqat adminlar uchun!",
        "cant_act_admin":   "❌ Admin ustida bu amalni bajarib bo'lmaydi!",
        "new_member":       "👋 *Assalomu alaykum, {mention}!*\nBizning guruhga xush kelibsiz! 🎉",
        "unmute_btn":       "🔊 Mute bekor qilish",
        "unban_btn":        "✅ Ban bekor qilish",
        "admins_notify":    "📢 *Guruh:* {chat}\n👤 *Muallif:* {user}\n\n⚠️ Sizni kimdir chaqirdi!",
        "no_reply":         "❌ Xabarga reply qiling!",
        "no_username":      "❌ Username kiriting: `/unban @username`",
    },
    "ru": {
        "welcome_bot":
            "👋 *Ассаламу алейкум!*\n\n"
            "Добро пожаловать в Beka Assistant! 🎉\n"
            "Выберите один из разделов ниже:",
        "btn_guide":        "📖 Руководство",
        "btn_add":          "➕ Добавить бота в группу",
        "btn_lang":         "🌐 Язык",
        "btn_admin":        "📞 Связаться с админом",
        "guide_text":
            "📖 *Beka Assistant — Полное руководство*\n\n"
            "*Команды группы (только для администраторов):*\n\n"
            "⚠️ `/warn @user` — предупреждение (при 4-х — кик)\n"
            "🔇 `/mute` — мут на 2 минуты (реплай)\n"
            "🚫 `/ban` — бан (реплай)\n"
            "✅ `/unban @user` — разбанить пользователя\n"
            "🗑 `/del` — удалить сообщение (реплай)\n\n"
            "*Для всех:*\n\n"
            "📢 `@admins` — уведомить администраторов\n\n"
            "*Автоматические функции:*\n\n"
            "👋 Приветствие новых участников\n"
            "🧹 Удаление системных сообщений о входе",
        "lang_choose":      "🌐 Выберите язык:",
        "lang_set":         "✅ Язык установлен: Русский 🇷🇺",
        "admin_contact":    f"📞 Связаться с админом:\n\n👤 {ADMIN_CONTACT}",
        "add_to_group":     "➕ Нажмите кнопку ниже, чтобы добавить бота в группу:",
        "warn_msg":         "⚠️ *{name}* получил предупреждение! `{count}/{max}`\n\n_{reason}_",
        "warn_kick":        "🚫 *{name}* исключён за {max} предупреждения!",
        "ban_msg":          "🚫 *{name}* заблокирован!",
        "unban_msg":        "✅ *{name}* разблокирован!",
        "mute_msg":         "🔇 *{name}* заглушен на 2 минуты!",
        "del_msg":          "🗑 Сообщение удалено.",
        "not_admin":        "❌ Эта команда только для администраторов!",
        "cant_act_admin":   "❌ Нельзя применять это действие к администратору!",
        "new_member":       "👋 *Ассаламу алейкум, {mention}!*\nДобро пожаловать в нашу группу! 🎉",
        "unmute_btn":       "🔊 Снять мут",
        "unban_btn":        "✅ Снять бан",
        "admins_notify":    "📢 *Группа:* {chat}\n👤 *Отправитель:* {user}\n\n⚠️ Вас вызвали!",
        "no_reply":         "❌ Ответьте на сообщение!",
        "no_username":      "❌ Укажите юзернейм: `/unban @username`",
    },
    "en": {
        "welcome_bot":
            "👋 *Assalamu alaykum!*\n\n"
            "Welcome to Beka Assistant Bot! 🎉\n"
            "Choose a section below:",
        "btn_guide":        "📖 Guide",
        "btn_add":          "➕ Add to Group",
        "btn_lang":         "🌐 Language",
        "btn_admin":        "📞 Contact Admin",
        "guide_text":
            "📖 *Beka Assistant — Full Guide*\n\n"
            "*Group commands (admins only):*\n\n"
            "⚠️ `/warn @user` — warn a user (auto-kick at 4 warns)\n"
            "🔇 `/mute` — mute for 2 minutes (reply)\n"
            "🚫 `/ban` — ban user (reply)\n"
            "✅ `/unban @user` — unban a user\n"
            "🗑 `/del` — delete message (reply)\n\n"
            "*For everyone:*\n\n"
            "📢 `@admins` — notify all admins\n\n"
            "*Automatic features:*\n\n"
            "👋 Welcome message for new members\n"
            "🧹 System join messages are deleted",
        "lang_choose":      "🌐 Choose language:",
        "lang_set":         "✅ Language set: English 🇬🇧",
        "admin_contact":    f"📞 Contact admin:\n\n👤 {ADMIN_CONTACT}",
        "add_to_group":     "➕ Press the button below to add the bot to your group:",
        "warn_msg":         "⚠️ *{name}* has been warned! `{count}/{max}`\n\n_{reason}_",
        "warn_kick":        "🚫 *{name}* was kicked after {max} warnings!",
        "ban_msg":          "🚫 *{name}* has been banned!",
        "unban_msg":        "✅ *{name}* has been unbanned!",
        "mute_msg":         "🔇 *{name}* has been muted for 2 minutes!",
        "del_msg":          "🗑 Message deleted.",
        "not_admin":        "❌ This command is for admins only!",
        "cant_act_admin":   "❌ You cannot apply this action to an admin!",
        "new_member":       "👋 *Assalamu alaykum, {mention}!*\nWelcome to our group! 🎉",
        "unmute_btn":       "🔊 Remove Mute",
        "unban_btn":        "✅ Remove Ban",
        "admins_notify":    "📢 *Group:* {chat}\n👤 *Sender:* {user}\n\n⚠️ Someone called you!",
        "no_reply":         "❌ Reply to a message!",
        "no_username":      "❌ Provide username: `/unban @username`",
    },
}

# chat language storage: {chat_id_or_user_id: "uz"|"ru"|"en"}
lang_store: dict[int, str] = {}

def t(key: str, chat_id: int, **kwargs) -> str:
    lang = lang_store.get(chat_id, "uz")
    text = LANGS[lang].get(key, LANGS["uz"][key])
    return text.format(**kwargs) if kwargs else text

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int) -> bool:
    try:
        member = await context.bot.get_chat_member(update.effective_chat.id, user_id)
        return member.status in ("administrator", "creator")
    except TelegramError:
        return False

def get_mention(user) -> str:
    name = user.full_name or user.username or str(user.id)
    return f"[{name}](tg://user?id={user.id})"

# ─────────────────────────────────────────────
#  /start
# ─────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    bot_username = (await context.bot.get_me()).username
    keyboard = [
        [InlineKeyboardButton(t("btn_guide", cid), callback_data="guide"),
         InlineKeyboardButton(t("btn_add", cid), url=f"https://t.me/{bot_username}?startgroup=add")],
        [InlineKeyboardButton(t("btn_lang", cid), callback_data="lang"),
         InlineKeyboardButton(t("btn_admin", cid), url=f"https://t.me/{ADMIN_CONTACT.lstrip('@')}")],
    ]
    await update.message.reply_text(
        t("welcome_bot", cid),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ─────────────────────────────────────────────
#  CALLBACK QUERIES
# ─────────────────────────────────────────────
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cid = update.effective_chat.id
    data = query.data

    if data == "guide":
        await query.edit_message_text(t("guide_text", cid), parse_mode="Markdown")

    elif data == "lang":
        kb = [[
            InlineKeyboardButton("🇺🇿 O'zbek", callback_data="set_lang_uz"),
            InlineKeyboardButton("🇷🇺 Русский", callback_data="set_lang_ru"),
            InlineKeyboardButton("🇬🇧 English", callback_data="set_lang_en"),
        ]]
        await query.edit_message_text(t("lang_choose", cid), reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("set_lang_"):
        lang = data.split("_")[-1]
        lang_store[cid] = lang
        await query.edit_message_text(t("lang_set", cid), parse_mode="Markdown")

    elif data.startswith("unmute_"):
        user_id = int(data.split("_")[1])
        if not await is_admin(update, context, query.from_user.id):
            await query.answer(t("not_admin", cid), show_alert=True)
            return
        await context.bot.restrict_chat_member(
            cid, user_id,
            ChatPermissions(
                can_send_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_send_polls=True,
                can_change_info=False,
                can_invite_users=True,
                can_pin_messages=False,
            )
        )
        await query.edit_message_text("✅ Mute bekor qilindi.")

    elif data.startswith("unban_"):
        user_id = int(data.split("_")[1])
        if not await is_admin(update, context, query.from_user.id):
            await query.answer(t("not_admin", cid), show_alert=True)
            return
        await context.bot.unban_chat_member(cid, user_id)
        await query.edit_message_text("✅ Ban bekor qilindi.")

# ─────────────────────────────────────────────
#  NEW MEMBER
# ─────────────────────────────────────────────
async def new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id
    for member in msg.new_chat_members:
        if member.is_bot:
            continue
        # delete join service message
        try:
            await msg.delete()
        except TelegramError:
            pass
        mention = get_mention(member)
        await context.bot.send_message(
            cid,
            t("new_member", cid, mention=mention),
            parse_mode="Markdown"
        )

# ─────────────────────────────────────────────
#  /warn
# ─────────────────────────────────────────────
async def warn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id
    invoker = msg.from_user

    if not await is_admin(update, context, invoker.id):
        await msg.reply_text(t("not_admin", cid))
        return

    target = None
    reason = "Sabab ko'rsatilmadi"

    if msg.reply_to_message:
        target = msg.reply_to_message.from_user
        reason = " ".join(context.args) if context.args else reason
    elif context.args:
        username = context.args[0].lstrip("@")
        reason = " ".join(context.args[1:]) if len(context.args) > 1 else reason
        try:
            chat_member = await context.bot.get_chat_member(cid, f"@{username}")
            target = chat_member.user
        except TelegramError:
            await msg.reply_text("❌ Foydalanuvchi topilmadi.")
            return
    else:
        await msg.reply_text(t("no_reply", cid))
        return

    if await is_admin(update, context, target.id):
        await msg.reply_text(t("cant_act_admin", cid))
        return

    warn_data.setdefault(cid, {})
    warn_data[cid][target.id] = warn_data[cid].get(target.id, 0) + 1
    count = warn_data[cid][target.id]

    if count >= MAX_WARNS:
        warn_data[cid][target.id] = 0
        await context.bot.ban_chat_member(cid, target.id)
        await msg.reply_text(
            t("warn_kick", cid, name=target.full_name, max=MAX_WARNS),
            parse_mode="Markdown"
        )
    else:
        await msg.reply_text(
            t("warn_msg", cid, name=target.full_name, count=count, max=MAX_WARNS, reason=reason),
            parse_mode="Markdown"
        )

# ─────────────────────────────────────────────
#  /ban
# ─────────────────────────────────────────────
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id
    invoker = msg.from_user

    if not await is_admin(update, context, invoker.id):
        await msg.reply_text(t("not_admin", cid))
        return

    if not msg.reply_to_message:
        await msg.reply_text(t("no_reply", cid))
        return

    target = msg.reply_to_message.from_user
    if await is_admin(update, context, target.id):
        await msg.reply_text(t("cant_act_admin", cid))
        return

    await context.bot.ban_chat_member(cid, target.id)
    kb = [[InlineKeyboardButton(t("unban_btn", cid), callback_data=f"unban_{target.id}")]]
    await msg.reply_text(
        t("ban_msg", cid, name=target.full_name),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# ─────────────────────────────────────────────
#  /unban
# ─────────────────────────────────────────────
async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id

    if not await is_admin(update, context, msg.from_user.id):
        await msg.reply_text(t("not_admin", cid))
        return

    if not context.args:
        await msg.reply_text(t("no_username", cid), parse_mode="Markdown")
        return

    username = context.args[0].lstrip("@")
    try:
        chat_member = await context.bot.get_chat_member(cid, f"@{username}")
        await context.bot.unban_chat_member(cid, chat_member.user.id)
        await msg.reply_text(
            t("unban_msg", cid, name=chat_member.user.full_name),
            parse_mode="Markdown"
        )
    except TelegramError as e:
        await msg.reply_text(f"❌ Xato: {e}")

# ─────────────────────────────────────────────
#  /mute
# ─────────────────────────────────────────────
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id

    if not await is_admin(update, context, msg.from_user.id):
        await msg.reply_text(t("not_admin", cid))
        return

    if not msg.reply_to_message:
        await msg.reply_text(t("no_reply", cid))
        return

    target = msg.reply_to_message.from_user
    if await is_admin(update, context, target.id):
        await msg.reply_text(t("cant_act_admin", cid))
        return

    mute_until = datetime.now().timestamp() + 120  # 2 minutes
    await context.bot.restrict_chat_member(
        cid, target.id,
        ChatPermissions(can_send_messages=False),
        until_date=int(mute_until)
    )
    kb = [[InlineKeyboardButton(t("unmute_btn", cid), callback_data=f"unmute_{target.id}")]]
    await msg.reply_text(
        t("mute_msg", cid, name=target.full_name),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )
    # auto unmute after 2 min
    await asyncio.sleep(120)
    try:
        await context.bot.restrict_chat_member(
            cid, target.id,
            ChatPermissions(
                can_send_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_send_polls=True,
                can_change_info=False,
                can_invite_users=True,
                can_pin_messages=False,
            )
        )
    except TelegramError:
        pass

# ─────────────────────────────────────────────
#  /del
# ─────────────────────────────────────────────
async def delete_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    cid = msg.chat.id

    if not await is_admin(update, context, msg.from_user.id):
        await msg.reply_text(t("not_admin", cid))
        return

    if not msg.reply_to_message:
        await msg.reply_text(t("no_reply", cid))
        return

    try:
        await msg.reply_to_message.delete()
        await msg.delete()
    except TelegramError as e:
        await msg.reply_text(f"❌ O'chirib bo'lmadi: {e}")

# ─────────────────────────────────────────────
#  @admins mention
# ─────────────────────────────────────────────
async def admins_mention(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return
    if "@admins" not in msg.text.lower():
        return

    cid = msg.chat.id
    sender = msg.from_user
    chat = await context.bot.get_chat(cid)

    try:
        admins = await context.bot.get_chat_administrators(cid)
    except TelegramError:
        return

    sender_name = get_mention(sender)
    notify_text = t(
        "admins_notify", cid,
        chat=chat.title or "Guruh",
        user=sender_name
    )

    for admin in admins:
        if admin.user.is_bot:
            continue
        try:
            await context.bot.send_message(
                admin.user.id,
                notify_text,
                parse_mode="Markdown"
            )
        except TelegramError:
            pass

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("warn",  warn))
    app.add_handler(CommandHandler("ban",   ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("mute",  mute))
    app.add_handler(CommandHandler("del",   delete_msg))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_member))
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)@admins"), admins_mention))

    logger.info("Beka Assistant Bot ishga tushdi ✅")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()