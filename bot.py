import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# قراءة التوكن واسم القناة من Environment Variables
TOKEN = os.getenv("TOKEN")          # ضع التوكن في إعدادات Render أو Railway
CHANNEL = os.getenv("CHANNEL")      # ضع اسم القناة مع @ في إعدادات Render أو Railway
CHANNEL_LINK = f"https://t.me/{CHANNEL.replace('@','')}"  # رابط القناة

def check_subscription(user_id):
    url = f"https://api.telegram.org/bot{TOKEN}/getChatMember?chat_id={CHANNEL}&user_id={user_id}"
    r = requests.get(url).json()
    status = r["result"]["status"]
    return status in ["member", "administrator", "creator"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if check_subscription(user_id):
        await update.message.reply_text("✅ أهلاً بك! أنت مشترك ويمكنك استخدام البوت الآن.")
    else:
        # زر الاشتراك + زر التحقق
        keyboard = [
            [InlineKeyboardButton("📢 اشترك في القناة", url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            f"⚠️ من فضلك اشترك أولاً في القناة: {CHANNEL}\nثم اضغط تحقق بعد الاشتراك.",
            reply_markup=reply_markup
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "check":
        if check_subscription(user_id):
            await query.edit_message_text("✅ شكراً لك! تم التحقق من اشتراكك ويمكنك الآن استخدام البوت.")
        else:
            keyboard = [
                [InlineKeyboardButton("📢 اشترك في القناة", url=CHANNEL_LINK)],
                [InlineKeyboardButton("✅ تحقق من الاشتراك", callback_data="check")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(
                f"⚠️ لم يتم العثور على اشتراكك بعد.\nمن فضلك اشترك في القناة: {CHANNEL}\nثم اضغط تحقق مرة أخرى.",
                reply_markup=reply_markup
            )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
