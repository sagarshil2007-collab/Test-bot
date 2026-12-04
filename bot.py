import asyncio
import json
import logging
import os
import sqlite3
import requests
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
)

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

API_KEY = "rsql_usr_6YfI5J4zuXimnKctVtr4DvXx6d6kMwt7"
API_BASE_URL = "https://num-or-addhar-info-api-parmanent.onrender.com/user"

PROMO_BOT_LINK = "https://t.me/https://t.me/CHETANxOSINT_bot"
API_CREDIT = "@CHETANxOSINT_bot API"

ADMIN_ID = 8489714123

PORT = int(os.getenv("PORT", "10000"))
WEBHOOK_BASE_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip()
WEBHOOK_SECRET_PATH = os.getenv("WEBHOOK_PATH", "telegram-webhook").strip().strip("/")

DB_PATH = "bot_database.db"

TEXTS = {
    "en": {
        "welcome": "👤 **User: {name}**\n\n💀 **Welcome to Ocean Bot**\n\nSelect an option from the menu below.\n\n_{credit}_",
        "access_denied": "⚠️ **Access Denied!**\n\nPlease join our main bot first.",
        "verify_btn": "✅ I Have Joined, Verify",
        "join_btn": "🚀 Join Our Main Bot",
        "search_btn": "🔍 Number Info",
        "aadhaar_btn": "🆔 Aadhaar Info",
        "profile_btn": "👤 Profile",
        "lang_btn": "🌐 Language",
        "refer_btn": "🎁 Refer & Earn",
        "all_lookups_btn": "🔎 All Lookups",
        "back_menu_btn": "🔙 Main Menu",
        "refresh_btn": "🔄 Refresh",
        "update_btn": "🔄 Bot Update",
        "contact_admin_btn": "📞 Contact Admin",
        "ask_number": "📱 Please send a 10-digit mobile number:",
        "ask_aadhaar": "🆔 Please send a 12-digit Aadhaar number:",
        "invalid_num": "❌ Please send exactly 10 digits!",
        "invalid_aadhaar": "❌ Please send exactly 12 digits!",
        "searching": "⏳ Searching... (API is a bit slow, please wait)",
        "not_found": "❌ No data found or API is busy right now!",
        "profile_text": "👤 **Your Profile**\n\n🆔 ID: `{uid}`\n🌐 Language: {l}\n\n_{credit}_",
        "select_lang": "🌐 Select Language:",
        "lang_changed": "✅ Language changed!",
        "refer_text": "🎁 **Refer & Earn**\n\nShare your link with friends.\n\nYour Link:\n`{link}`\n\n_{credit}_",
        "refer_success": "🎉 You joined via a referral link!",
        "bot_updated": "✅ **Bot is up to date!**\n\nAll systems are working perfectly. Use the menu below to continue.\n\n_{credit}_",
        "lookup_prompt": "🔍 **Please send your input for {name}:**",
        "lookup_title": "🔎 **{name} Lookup**"
    },
    "bn": {
        "welcome": "👤 **ইউজার: {name}**\n\n💀 **ওশান বটে স্বাগতম**\n\nনিচের মেনু থেকে অপশন বেছে নিন।\n\n_{credit}_",
        "access_denied": "⚠️ **অ্যাক্সেস ডিনাইড!**\n\nপ্রথমে আমাদের মেইন বটে জয়েন করুন।",
        "verify_btn": "✅ আমি জয়েন করেছি, ভেরিফাই করুন",
        "join_btn": "🚀 মেইন বটে জয়েন করুন",
        "search_btn": "🔍 নাম্বার ইনফো",
        "aadhaar_btn": "🆔 আধার ইনফো",
        "profile_btn": "👤 প্রোফাইল",
        "lang_btn": "🌐 ভাষা",
        "refer_btn": "🎁 রেফার করে বন্ধুদের ইনভাইট করুন",
        "all_lookups_btn": "🔎 সব লুকআপ",
        "back_menu_btn": "🔙 মেইন মেনু",
        "refresh_btn": "🔄 রিফ্রেশ",
        "update_btn": "🔄 বট আপডেট",
        "contact_admin_btn": "📞 এডমিনের সাথে যোগাযোগ",
        "ask_number": "📱 দয়া করে ১০ ডিজিটের নাম্বার দিন:",
        "ask_aadhaar": "🆔 দয়া করে ১২ ডিজিটের আধার নাম্বার দিন:",
        "invalid_num": "❌ সঠিক ১০ ডিজিটের নাম্বার দিন!",
        "invalid_aadhaar": "❌ সঠিক ১২ ডিজিটের আধার নাম্বার দিন!",
        "searching": "⏳ সার্চ করা হচ্ছে... (এপিআই একটু স্লো, অপেক্ষা করুন)",
        "not_found": "❌ কোনো ডাটা পাওয়া যায়নি বা এপিআই ব্যস্ত!",
        "profile_text": "👤 **প্রোফাইল**\n\n🆔 আইডি: `{uid}`\n🌐 ভাষা: {l}\n\n_{credit}_",
        "select_lang": "🌐 ভাষা নির্বাচন করুন:",
        "lang_changed": "✅ ভাষা পরিবর্তন হয়েছে!",
        "refer_text": "🎁 **রেফার করে বন্ধুদের ইনভাইট করুন**\n\nআপনার লিংকটি বন্ধুদের সাথে শেয়ার করুন।\n\nআপনার লিংক:\n`{link}`\n\n_{credit}_",
        "refer_success": "🎉 আপনি একজন রেফারারের লিংকে ক্লিক করেছেন!",
        "bot_updated": "✅ **বট আপ টু ডেট আছে!**\n\nসবকিছু ঠিকঠাক কাজ করছে। নিচের মেনু থেকে পরবর্তী কাজ করুন।\n\n_{credit}_",
        "lookup_prompt": "🔍 **{name} এর জন্য আপনার ইনপুট দিন:**",
        "lookup_title": "🔎 **{name} লুকআপ**"
    },
    "hi": {
        "welcome": "👤 **उपयोगकर्ता: {name}**\n\n💀 **ओशन बॉट में आपका स्वागत है**\n\nनीचे दिए गए मेनू से एक विकल्प चुनें।\n\n_{credit}_",
        "access_denied": "⚠️ **पहुंच अस्वीकृत!**\n\nकृपया पहले मुख्य बॉट से जुड़ें।",
        "verify_btn": "✅ मैं जुड़ गया हूँ, सत्यापित करें",
        "join_btn": "🚀 मुख्य बॉट से जुड़ें",
        "search_btn": "🔍 नंबर जानकारी",
        "aadhaar_btn": "🆔 आधार जानकारी",
        "profile_btn": "👤 प्रोफ़ाइल",
        "lang_btn": "🌐 भाषा",
        "refer_btn": "🎁 रेफर करें और दोस्तों को आमंत्रित करें",
        "all_lookups_btn": "🔎 सभी लुकअप",
        "back_menu_btn": "🔙 मुख्य मेनू",
        "refresh_btn": "🔄 रीफ्रेश",
        "update_btn": "🔄 बॉट अपडेट",
        "contact_admin_btn": "📞 एडमिन से संपर्क करें",
        "ask_number": "📱 कृपया 10 अंकों का नंबर भेजें:",
        "ask_aadhaar": "🆔 कृपया 12 अंकों का आधार नंबर भेजें:",
        "invalid_num": "❌ ठीक 10 अंक भेजें!",
        "invalid_aadhaar": "❌ ठीक 12 अंक भेजें!",
        "searching": "⏳ खोज की जा रही है... (एपीआई थोड़ा धीमा है, कृपया प्रतीक्षा करें)",
        "not_found": "❌ कोई डेटा नहीं मिला या एपीआई व्यस्त है!",
        "profile_text": "👤 **प्रोफ़ाइल**\n\n🆔 आईडी: `{uid}`\n🌐 भाषा: {l}\n\n_{credit}_",
        "select_lang": "🌐 भाषा चुनें:",
        "lang_changed": "✅ भाषा बदल गई!",
        "refer_text": "🎁 **रेफर करें और दोस्तों को आमंत्रित करें**\n\nअपना लिंक दोस्तों के साथ साझा करें।\n\nआपका लिंक:\n`{link}`\n\n_{credit}_",
        "refer_success": "🎉 आपने रेफरल लिंक के माध्यम से जुड़े हैं!",
        "bot_updated": "✅ **बॉट अप टू डेट है!**\n\nसब कुछ ठीक से काम कर रहा है। नीचे दिए गए मेनू का उपयोग करें।\n\n_{credit}_",
        "lookup_prompt": "🔍 **{name} के लिए अपना इनपुट भेजें:**",
        "lookup_title": "🔎 **{name} लुकअप**"
    }
}

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, is_joined INTEGER DEFAULT 0, language TEXT DEFAULT 'en', 
            state TEXT DEFAULT NULL, referrer_id INTEGER DEFAULT NULL)""")
        conn.commit()

def get_user(uid):
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT is_joined, language, state, referrer_id FROM users WHERE user_id = ?", (uid,))
        user = c.fetchone()
        if not user:
            c.execute("INSERT INTO users (user_id) VALUES (?)", (uid,))
            conn.commit()
            user = (0, "en", None, None)
        return user

def update_user(uid, col, val):
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute(f"UPDATE users SET {col} = ? WHERE user_id = ?", (val, uid))
        conn.commit()

def get_user_info(query, search_type):
    url = f"{API_BASE_URL}?type={search_type}&key={API_KEY}&term={query}"
    for attempt in range(3):
        try:
            res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=50)
            if res.status_code == 200:
                data = res.json()
                if data.get("ok") is True and isinstance(data.get("results"), list) and len(data.get("results")) > 0:
                    return data["results"]
            asyncio.sleep(2) 
        except Exception as e:
            logging.error(f"API Error: {e}")
            asyncio.sleep(2)
    return None

def get_lookup_api(lookup_type, term):
    apis = {
        "phone": f"https://num-or-addhar-info-api-parmanent.onrender.com/user?type=num&key={API_KEY}&term={term}",
        "aadhaar": f"https://num-or-addhar-info-api-parmanent.onrender.com/user?type=aadhar&key={API_KEY}&term={term}",
        "gst": f"https://api.example.com/gst/{term}",
        "upi": f"https://api.example.com/upi/{term}", 
        "ifsc": f"https://ifsc.razorpay.com/{term}",
        "pincode": f"https://api.postalpincode.in/pincode/{term}",
        "vehicle": f"https://api.example.com/vehicle/{term}",
        "pan": f"https://api.example.com/pan/{term}",
        "ip": f"https://ipapi.co/{term}/json/",
        "weather": f"https://wttr.in/{term}?format=j1",
        "family": f"https://api.example.com/family/{term}",
        "instagram": f"https://api.example.com/instagram/{term}",
        "tg": f"https://tg-2-num-api-org.vercel.app/api/search?userid={term}",
        "email": f"https://api.example.com/email/{term}",
        "imei": f"https://api.example.com/imei/{term}",
        "rashan": f"https://api.example.com/rashan/{term}"
    }
    return apis.get(lookup_type, apis["phone"])

def get_lookup_names():
    return {
        "phone": "📱 Phone Number",
        "aadhaar": "🆔 Aadhaar Card",
        "gst": "🏢 GST Number",
        "upi": "💸 UPI ID",
        "ifsc": "🏦 IFSC Code",
        "pincode": "📮 Pincode",
        "vehicle": "🚗 Vehicle RC",
        "pan": "🪪 PAN Card",
        "ip": "🌐 IP Address",
        "weather": "🌤️ Weather",
        "family": "👨‍👩‍👧‍👦 Family Details",
        "instagram": "📷 Instagram Profile",
        "tg": "📡 Telegram Profile",
        "email": "📧 Email Address",
        "imei": "🔢 IMEI Number",
        "rashan": "🍛 RASHAN Card"
    }

def get_lookup_kb(lang):
    t = TEXTS.get(lang, TEXTS["en"])
    buttons = []
    items = list(get_lookup_names().items())
    for i in range(0, len(items), 2):
        row = []
        for name, label in items[i:i+2]:
            row.append(InlineKeyboardButton(label, callback_data=f"lk_{name}"))
        buttons.append(row)
    
    buttons.append([InlineKeyboardButton(t["back_menu_btn"], callback_data="back_menu")])
    return InlineKeyboardMarkup(buttons)

def get_main_kb(lang):
    t = TEXTS.get(lang, TEXTS["en"])
    return ReplyKeyboardMarkup([
        [KeyboardButton(t["search_btn"]), KeyboardButton(t["aadhaar_btn"])],
        [KeyboardButton(t["profile_btn"]), KeyboardButton(t["refer_btn"])],
        [KeyboardButton(t["lang_btn"]), KeyboardButton(t["all_lookups_btn"])],
        [KeyboardButton(t["back_menu_btn"]), KeyboardButton(t["refresh_btn"])],
        [KeyboardButton(t["update_btn"]), KeyboardButton(t["contact_admin_btn"])]
    ], resize_keyboard=True)

def get_join_kb(lang):
    t = TEXTS.get(lang, TEXTS["en"])
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t["join_btn"], url=PROMO_BOT_LINK)],
        [InlineKeyboardButton(t["verify_btn"], callback_data="verify_join")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    first_name = update.effective_user.first_name or "User"
    user_data = get_user(uid)
    is_joined, lang, _, referrer_id = user_data
    
    if not is_joined:
        await update.message.reply_text(TEXTS[lang]["access_denied"], reply_markup=get_join_kb(lang), parse_mode="Markdown")
        return

    if context.args and referrer_id is None:
        try:
            ref_uid = int(context.args[0])
            if ref_uid != uid:
                update_user(uid, "referrer_id", ref_uid)
                try:
                    await context.bot.send_message(ref_uid, "🎉 Someone joined using your referral link!")
                except:
                    pass
                await update.message.reply_text(TEXTS[lang]["refer_success"])
        except ValueError:
            pass

    update_user(uid, "state", None)
    
    welcome_text = TEXTS[lang]["welcome"].format(name=first_name, credit=API_CREDIT)
    await update.message.reply_text(welcome_text, reply_markup=get_main_kb(lang), parse_mode="Markdown")

async def verify_join_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    first_name = query.from_user.first_name or "User"
    update_user(uid, "is_joined", 1)
    
    user_data = get_user(uid)
    lang = user_data[1]
    
    await query.message.delete()
    welcome_text = TEXTS[lang]["welcome"].format(name=first_name, credit=API_CREDIT)
    await context.bot.send_message(uid, welcome_text, reply_markup=get_main_kb(lang), parse_mode="Markdown")

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    uid = update.effective_user.id
    text = update.message.text.strip()
    
    user_data = get_user(uid)
    is_joined, lang, state, _ = user_data
    t = TEXTS.get(lang, TEXTS["en"])

    if not is_joined:
        await update.message.reply_text(t["access_denied"], reply_markup=get_join_kb(lang), parse_mode="Markdown")
        return

    if text == t["back_menu_btn"]:
        update_user(uid, "state", None)
        await update.message.reply_text("💀 Main Menu", reply_markup=get_main_kb(lang))
    elif text == t["refresh_btn"]:
        await start(update, context)
    elif text == t["update_btn"]:
        await update.message.reply_text(t["bot_updated"].format(credit=API_CREDIT), parse_mode="Markdown")
    elif text == t["contact_admin_btn"]:
        await update.message.reply_text(
            f"📞 **Contact Admin**\n\nPlease contact the admin for any help or support.\n\n_{API_CREDIT}_", 
            parse_mode="Markdown"
        )
    elif text == t["search_btn"]:
        update_user(uid, "state", "search")
        await update.message.reply_text(t["ask_number"])
    elif text == t["aadhaar_btn"]:
        update_user(uid, "state", "aadhaar")
        await update.message.reply_text(t["ask_aadhaar"])
    elif text == t["all_lookups_btn"]:
        await update.message.reply_text("🔎 **Select a Lookup Type:**", reply_markup=get_lookup_kb(lang))
    elif text == t["profile_btn"]:
        await update.message.reply_text(t["profile_text"].format(uid=uid, l=lang.upper(), credit=API_CREDIT), parse_mode="Markdown")
    elif text == t["refer_btn"]:
        bot_username = context.bot.username
        ref_link = f"https://t.me/{bot_username}?start={uid}"
        await update.message.reply_text(t["refer_text"].format(link=ref_link, credit=API_CREDIT), parse_mode="Markdown")
    elif text == t["lang_btn"]:
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"), InlineKeyboardButton("🇧🇩 বাংলা", callback_data="lang_bn"), InlineKeyboardButton("🇮🇳 हिन्दी", callback_data="lang_hi")]])
        await update.message.reply_text(t["select_lang"], reply_markup=kb)
    
    elif state and state.startswith("lookup_"):
        lookup_type = state.replace("lookup_", "")
        msg = await update.message.reply_text(t["searching"])
        
        api_url = get_lookup_api(lookup_type, text)
        try:
            res = await asyncio.to_thread(requests.get, api_url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
            if res.status_code == 200:
                result = res.text
                if len(result) > 4000:
                    result = result[:4000] + "\n... (truncated)"
                await msg.edit_text(f"🔍 **Data Found**\n\n```json\n{result}\n```\n\n_{API_CREDIT}_", parse_mode="Markdown")
            else:
                await msg.edit_text(t["not_found"])
        except Exception as e:
            logging.error(f"Lookup API Error: {e}")
            await msg.edit_text(t["not_found"])
        update_user(uid, "state", None)
    
    elif state == "search" or state == "aadhaar":
        if state == "search" and (not text.isdigit() or len(text) != 10):
            await update.message.reply_text(t["invalid_num"])
            return
        if state == "aadhaar" and (not text.isdigit() or len(text) != 12):
            await update.message.reply_text(t["invalid_aadhaar"])
            return

        msg = await update.message.reply_text(t["searching"])
        search_type = "num" if state == "search" else "aadhar"
        
        data = await asyncio.to_thread(get_user_info, text, search_type)

        if data:
            result = json.dumps(data, indent=2, ensure_ascii=False)
            if len(result) > 4000:
                result = result[:4000] + "\n... (truncated)"
            await msg.edit_text(f"🔍 **Data Found**\n\n```json\n{result}\n```\n\n_{API_CREDIT}_", parse_mode="Markdown")
        else:
            await msg.edit_text(t["not_found"])
        update_user(uid, "state", None)

async def lookup_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    
    if query.data == "back_menu":
        await query.message.delete()
        await context.bot.send_message(uid, "💀 Main Menu", reply_markup=get_main_kb(get_user(uid)[1]))
        return
        
    data = query.data.replace("lk_", "")
    user_data = get_user(uid)
    lang = user_data[1]
    t = TEXTS.get(lang, TEXTS["en"])
    
    lookup_name = get_lookup_names().get(data, data)
    update_user(uid, "state", f"lookup_{data}")
    
    await query.edit_message_text(
        t["lookup_prompt"].format(name=lookup_name) + f"\n\n_{API_CREDIT}_", 
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_menu")]])
    )

async def lang_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    new_lang = query.data.split("_")[1]
    update_user(uid, "language", new_lang)
    await query.edit_message_text(TEXTS[new_lang]["lang_changed"])
    await context.bot.send_message(uid, f"💀 **Menu Updated**\n\n_{API_CREDIT}_", reply_markup=get_main_kb(new_lang))

def main():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(verify_join_cb, pattern="^verify_join$"))
    app.add_handler(CallbackQueryHandler(lookup_cb, pattern="^lk_|^back_menu$"))
    app.add_handler(CallbackQueryHandler(lang_cb, pattern="^lang_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))

    if WEBHOOK_BASE_URL:
        webhook_url = f"{WEBHOOK_BASE_URL.rstrip('/')}/{WEBHOOK_SECRET_PATH}"
        app.run_webhook(listen="0.0.0.0", port=PORT, url_path=WEBHOOK_SECRET_PATH, webhook_url=webhook_url, drop_pending_updates=True)
    else:
        app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
