# ============================================================
#   🤖 PRO TELEGRAM BOT - 24/7 WEBHOOK
#   Platform: Render.com (Free)
# ============================================================

import logging
import os
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from flask import Flask, request
import threading
import asyncio
import json
from datetime import datetime
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8781959394:AAE73zqin_eZzH0JX_KqZuWSauytLeMRakE")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://YOUR-APP.onrender.com")
PORT = int(os.environ.get("PORT", 10000))
ADMIN_ID = int(os.environ.get("1221", 0))

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def register_user(user):
    users = load_users()
    uid = str(user.id)
    if uid not in users:
        users[uid] = {"id": user.id, "name": user.full_name, "username": user.username or "N/A", "joined": datetime.now().strftime("%Y-%m-%d %H:%M"), "messages": 0}
        save_users(users)
        return True
    users[uid]["messages"] = users[uid].get("messages", 0) + 1
    save_users(users)
    return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    is_new = register_user(user)
    if is_new and ADMIN_ID:
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=f"🆕 *مستخدم جديد!*\n👤 {user.full_name}\n🆔 `{user.id}`", parse_mode="Markdown")
        except: pass
    keyboard = [
        [InlineKeyboardButton("📋 الأوامر", callback_data="help"), InlineKeyboardButton("⚙️ الإعدادات", callback_data="settings")],
        [InlineKeyboardButton("🌤 الطقس", callback_data="weather"), InlineKeyboardButton("📊 إحصائيات", callback_data="stats")],
        [InlineKeyboardButton("ℹ️ عن البوت", callback_data="about")],
    ]
    await update.message.reply_text(f"✨ *أهلاً {user.first_name}!*\n\n🤖 بوت يعمل **24/7**\n{'🎉 أهلاً بك للمرة الأولى!' if is_new else '👋 مرحباً بعودتك!'}\n\n📌 *اختر من القائمة:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📋 *الأوامر:*\n\n🔹 /start\n🔹 /weather [مدينة]\n🔹 /time\n🔹 /calc [عملية]\n🔹 /joke\n🔹 /id\n🔹 /stats\n🔹 /broadcast (أدمن)\n🔹 /users (أدمن)", parse_mode="Markdown")

async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("🌤 استخدام: `/weather الجزائر`", parse_mode="Markdown"); return
    city = " ".join(context.args)
    api_key = os.environ.get("WEATHER_API_KEY", "")
    if not api_key:
        await update.message.reply_text(f"🌤 *الطقس في {city}*\n\n⚠️ أضف WEATHER_API_KEY في المتغيرات", parse_mode="Markdown"); return
    try:
        res = requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=ar", timeout=10).json()
        if res.get("cod") != 200:
            await update.message.reply_text(f"❌ المدينة '{city}' غير موجودة!"); return
        await update.message.reply_text(f"🌤 *{city}*\n🌡️ {res['main']['temp']}°C\n💧 {res['main']['humidity']}%\n💨 {res['wind']['speed']} م/ث\n📝 {res['weather'][0]['description']}", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ خطأ: {e}")

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now()
    await update.message.reply_text(f"🕐 *الوقت:*\n📅 {now.strftime('%Y-%m-%d')}\n⏰ {now.strftime('%H:%M:%S')}", parse_mode="Markdown")

async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("🔢 استخدام: `/calc 2+2`", parse_mode="Markdown"); return
    try:
        expr = " ".join(context.args)
        if all(c in set("0123456789+-*/.() ") for c in expr):
            await update.message.reply_text(f"🔢 `{expr}` = **{eval(expr)}**", parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ عملية غير صحيحة!")
    except:
        await update.message.reply_text("❌ خطأ في الحساب!")

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import random
    jokes = ["😂 قال المبرمج لأمه: سأصحح الخطأ بعد 5 دقائق...\nالأم: هذا ما قلته منذ 5 سنوات!", "😆 لماذا لا يحب المبرمجون الطبيعة؟\nلأن فيها الكثير من الـ bugs! 🐛", "🤣 - عندي مشكلة في الكود!\n- كيف كان يشتغل قبل؟\n- لم يشتغل أبداً 😂"]
    await update.message.reply_text(random.choice(jokes))

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    await update.message.reply_text(f"🆔 *معلوماتك:*\n👤 {u.full_name}\n🔗 @{u.username or 'N/A'}\n🆔 `{u.id}`", parse_mode="Markdown")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = load_users()
    d = users.get(str(update.effective_user.id), {})
    await update.message.reply_text(f"📊 *إحصائياتك:*\n💬 الرسائل: {d.get('messages',0)}\n📅 انضمام: {d.get('joined','N/A')}\n👥 المستخدمين: {len(users)}", parse_mode="Markdown")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ للأدمن فقط!"); return
    if not context.args:
        await update.message.reply_text("📢 `/broadcast رسالتك`", parse_mode="Markdown"); return
    msg = " ".join(context.args)
    users = load_users(); sent = 0; failed = 0
    s = await update.message.reply_text(f"📤 جاري الإرسال لـ {len(users)} مستخدم...")
    for uid in users:
        try:
            await context.bot.send_message(chat_id=int(uid), text=f"📢 *رسالة الأدمن:*\n\n{msg}", parse_mode="Markdown"); sent += 1
        except: failed += 1
    await s.edit_text(f"✅ نجح: {sent} | ❌ فشل: {failed}")

async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ للأدمن فقط!"); return
    users = load_users()
    text = f"👥 *المستخدمين ({len(users)}):*\n\n" + "\n".join([f"• {d['name']} — `{uid}`" for uid, d in list(users.items())[:15]])
    await update.message.reply_text(text, parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    back = [[InlineKeyboardButton("🏠 رجوع", callback_data="home")]]
    data = query.data
    if data == "home":
        kb = [[InlineKeyboardButton("📋 الأوامر", callback_data="help"), InlineKeyboardButton("⚙️ الإعدادات", callback_data="settings")],
              [InlineKeyboardButton("🌤 الطقس", callback_data="weather"), InlineKeyboardButton("📊 إحصائيات", callback_data="stats")],
              [InlineKeyboardButton("ℹ️ عن البوت", callback_data="about")]]
        await query.edit_message_text("🏠 *الصفحة الرئيسية*\n\nاختر من القائمة:", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    elif data == "help":
        await query.edit_message_text("📋 *الأوامر:*\n\n🔹 /start\n🔹 /weather\n🔹 /time\n🔹 /calc\n🔹 /joke\n🔹 /id\n🔹 /stats", reply_markup=InlineKeyboardMarkup(back), parse_mode="Markdown")
    elif data == "about":
        await query.edit_message_text("ℹ️ *عن البوت:*\n\n🤖 بوت احترافي\n⚡️ يعمل 24/7\n🔗 Render.com\n💡 Webhook Mode", reply_markup=InlineKeyboardMarkup(back), parse_mode="Markdown")
    elif data == "stats":
        users = load_users(); d = users.get(str(query.from_user.id), {})
        await query.edit_message_text(f"📊 *إحصائياتك:*\n💬 {d.get('messages',0)} رسالة\n📅 {d.get('joined','N/A')}\n👥 {len(users)} مستخدم", reply_markup=InlineKeyboardMarkup(back), parse_mode="Markdown")
    elif data == "weather":
        await query.edit_message_text("🌤 اكتب: `/weather الجزائر`", reply_markup=InlineKeyboardMarkup(back), parse_mode="Markdown")
    elif data == "settings":
        await query.edit_message_text("⚙️ *الإعدادات:*\n\nقريباً!", reply_markup=InlineKeyboardMarkup(back), parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; register_user(user); text = update.message.text
    greetings = ["مرحبا", "هلا", "سلام", "صباح", "مساء", "hi", "hello", "salam", "wach rak", "labas"]
    if any(g in text.lower() for g in greetings):
        await update.message.reply_text(f"👋 وعليكم السلام {user.first_name}!\nكيف يمكنني مساعدتك؟ /help 😊")
    elif "شكرا" in text or "merci" in text.lower() or "thanks" in text.lower():
        await update.message.reply_text("😊 العفو! دائماً في خدمتك 🌟")
    else:
        await update.message.reply_text(f"👋 أهلاً {user.first_name}!\nجرب الأوامر المتاحة 👉 /help", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📋 الأوامر", callback_data="help")]]))

flask_app = Flask(__name__)
application = None

@flask_app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    update_data = request.get_json(force=True)
    asyncio.run(process_update(update_data))
    return "OK", 200

@flask_app.route("/", methods=["GET"])
def index():
    return "🤖 Bot is ALIVE 24/7! ✅", 200

@flask_app.route("/health", methods=["GET"])
def health():
    return {"status": "running", "mode": "webhook"}, 200

async def process_update(update_data):
    update = Update.de_json(update_data, application.bot)
    await application.process_update(update)

async def setup_bot():
    global application
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("weather", weather))
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("calc", calc))
    application.add_handler(CommandHandler("joke", joke))
    application.add_handler(CommandHandler("id", get_id))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("broadcast", broadcast))
    application.add_handler(CommandHandler("users", list_users))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    await application.initialize()
    await application.bot.set_webhook(f"{WEBHOOK_URL}/{BOT_TOKEN}")
    logger.info(f"✅ Webhook: {WEBHOOK_URL}/{BOT_TOKEN}")

def run_bot():
    asyncio.run(setup_bot())

if __name__ == "__main__":
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    import time; time.sleep(3)
    flask_app.run(host="0.0.0.0", port=PORT)
