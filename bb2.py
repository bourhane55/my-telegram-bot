
# =========================================
# Problem Analyzer Bot for Telegram
# =========================================

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters)

# -----------------------------
# ضع التوكن الجديد هنا
# -----------------------------
TOKEN = '8299170161:AAH0RuCnLkaBuOL1N-uSBvBxD6FxyO6XYt4'

# -----------------------------
# تخزين بيانات المستخدم مؤقتًا
# -----------------------------
user_data_store = {}

# -----------------------------
# /start
# -----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data_store[user_id] = {}
    await update.message.reply_text(
        "👋 مرحبا! اكتب اسم المشكلة التي تريد تحليلها:"
    )

# -----------------------------
# استقبال اسم المشكلة
# -----------------------------
async def handle_problem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if not text:
        await update.message.reply_text("⚠️ لم تكتب أي شيء. اكتب اسم المشكلة.")
        return

    user_data_store[user_id]["problem"] = text

    # اختيار العنصر
    keyboard = [
        [InlineKeyboardButton("🌦 المناخ", callback_data="climate")],
        [InlineKeyboardButton("🌍 الأرض", callback_data="land")],
        [InlineKeyboardButton("💰 التمويل", callback_data="finance")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("اختر عنصر لتحليل الأسباب:", reply_markup=reply_markup)

# -----------------------------
# اختيار العنصر
# -----------------------------
async def handle_element(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    user_data_store[user_id]["element"] = query.data
    await query.message.reply_text(
        "📌 الآن اكتب 5 أسباب لهذا العنصر، كل سبب في سطر منفصل:"
    )

# -----------------------------
# استقبال 5 أسباب
# -----------------------------
async def handle_causes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    causes = [c.strip() for c in update.message.text.split("\n") if c.strip()]

    if len(causes) != 5:
        await update.message.reply_text("⚠️ يجب كتابة 5 أسباب بالضبط، كل سبب في سطر منفصل.")
        return

    user_data_store[user_id]["causes"] = causes
    user_data_store[user_id]["scores"] = []

    await update.message.reply_text(f"قيّم السبب الأول:\n{causes[0]}\nاكتب رقم من 1 إلى 5")

# -----------------------------
# استقبال التقييم لكل سبب
# -----------------------------
async def handle_score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        score = int(update.message.text)
        if score < 1 or score > 5:
            raise ValueError
    except:
        await update.message.reply_text("⚠️ اكتب رقم صحيح من 1 إلى 5 فقط.")
        return

    user_data_store[user_id]["scores"].append(score)
    scores = user_data_store[user_id]["scores"]
    causes = user_data_store[user_id]["causes"]

    if len(scores) < 5:
        await update.message.reply_text(f"قيّم السبب التالي:\n{causes[len(scores)]}\nاكتب رقم من 1 إلى 5")
    else:
        max_score = max(scores)
        index = scores.index(max_score)
        best_cause = causes[index]
        await update.message.reply_text(
            f"📊 التحليل النهائي:\n\nالسبب الأكثر أهمية:\n{best_cause}\nبتقييم: {max_score}/5"
        )

# -----------------------------
# تشغيل البوت
# -----------------------------
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(handle_element))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_problem))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_causes))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_score))

app.run_polling()