import telebot
from telebot import types
import json
import os
import re
from datetime import datetime

TOKEN = "8661818179:AAF6nlmw69zhhlA9_tTxRKjAHSJPsEH3kpU"
ADMIN_IDS = [6177820701, 6812332582]

bot = telebot.TeleBot(TOKEN)
DATA_FILE = "apps.json"
user_data = {}

# ===== ТЕКСТЫ =====
TEXTS = {
    "ru": {
        "language_prompt": "🌐 *Выберите язык:*",
        "welcome": "🇷🇺 *СЛУЖИМ РОССИИ РФ*\n\nЗдравствуйте! Я Сергей, помощник по контрактной службе.",
        "consent": "📋 *Согласие на обработку персональных данных*\n\nДля подачи заявки нам необходимо ваше согласие на обработку персональных данных.\n\nВаши данные будут использоваться только для целей отбора кандидатов и не будут переданы третьим лицам.\n\n*Вы согласны?*",
        "consent_yes": "✅ Спасибо!",
        "consent_no": "❌ Без согласия мы не можем принять вашу заявку.",
        "apply": "📝 Подать заявку",
        "hotline": "📞 Горячая линия",
        "info": "ℹ️ Информация",
        "ask_fio": "📝 Введите ваше ФИО полностью:",
        "ask_city": "📍 Введите ваш город:",
        "ask_phone": "📞 Введите ваш номер телефона:",
        "invalid_phone": "❌ Неверный номер. Введите 10-15 цифр:",
        "app_success": "✅ *ЗАЯВКА #{id} ПРИНЯТА!*\n\nСпасибо! Мы свяжемся с вами в ближайшее время.",
        "already_applied": "❗ Вы уже подали заявку. Ожидайте ответа администратора.",
        "hotline_text": "📞 *Горячая линия:* 8-800-201-20-07",
        "info_text": "ℹ️ *ИНФОРМАЦИЯ О СЛУЖБЕ*\n\n💰 *Зарплата:* от 200 000 рублей в месяц\n🏠 *Военная ипотека:* до 6 млн рублей, ставка 3%\n🏥 *Соцпакет:* бесплатная медицина, санатории\n🌍 *География:* вся Россия + Африканский корпус\n📄 *Требования:* возраст 18-60 лет, здоровье А или Б\n\n📞 *Горячая линия:* 8-800-201-20-07\n🌐 *Сайт:* [служироссии.рф](http://служироссии.рф)"
    },
    "en": {
        "language_prompt": "🌐 *Select language:*",
        "welcome": "🇺🇸 *SERVE RUSSIA*\n\nHello! I'm Sergey, contract service assistant.",
        "consent": "📋 *Consent to personal data processing*\n\nTo submit an application, we need your consent to process personal data.\n\nYour data will be used only for candidate selection purposes and will not be shared with third parties.\n\n*Do you agree?*",
        "consent_yes": "✅ Thank you!",
        "consent_no": "❌ Without consent, we cannot accept your application.",
        "apply": "📝 Submit application",
        "hotline": "📞 Hotline",
        "info": "ℹ️ Info",
        "ask_fio": "📝 Enter your full name:",
        "ask_city": "📍 Enter your city:",
        "ask_phone": "📞 Enter your phone number:",
        "invalid_phone": "❌ Invalid number. Enter 10-15 digits:",
        "app_success": "✅ *APPLICATION #{id} ACCEPTED!*\n\nThank you! We will contact you shortly.",
        "already_applied": "❗ You have already submitted an application. Waiting for admin response.",
        "hotline_text": "📞 *Hotline:* 8-800-201-20-07",
        "info_text": "ℹ️ *SERVICE INFORMATION*\n\n💰 *Salary:* from 200,000 rubles per month\n🏠 *Military mortgage:* up to 6 million rubles, 3% rate\n🏥 *Social package:* free medicine, resorts\n🌍 *Geography:* all Russia + African Corps\n📄 *Requirements:* age 18-60, health A or B\n\n📞 *Hotline:* 8-800-201-20-07\n🌐 *Website:* [sluzhim.ru](http://служироссии.рф)"
    }
}

def get_text(lang, key):
    return TEXTS.get(lang, TEXTS["ru"]).get(key, "")

def create_language_inline_keyboard():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"))
    kb.add(types.InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"))
    return kb

def create_consent_inline_keyboard(lang):
    kb = types.InlineKeyboardMarkup()
    if lang == "ru":
        kb.add(types.InlineKeyboardButton("✅ Да, я согласен", callback_data="consent_yes"))
        kb.add(types.InlineKeyboardButton("❌ Нет, я не согласен", callback_data="consent_no"))
    else:
        kb.add(types.InlineKeyboardButton("✅ Yes, I agree", callback_data="consent_yes"))
        kb.add(types.InlineKeyboardButton("❌ No, I disagree", callback_data="consent_no"))
    return kb

def create_retry_inline_keyboard(lang):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔄 /start", callback_data="start_over"))
    return kb

def create_apply_inline_keyboard(lang):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(get_text(lang, "apply"), callback_data="apply"))
    return kb

def create_menu_inline_keyboard(lang):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton(get_text(lang, "hotline"), callback_data="hotline"))
    kb.add(types.InlineKeyboardButton(get_text(lang, "info"), callback_data="info"))
    return kb

def load_apps():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_apps(apps):
    with open(DATA_FILE, "w") as f:
        json.dump(apps, f, ensure_ascii=False, indent=2)

def get_user_link(user_id):
    try:
        chat = bot.get_chat(user_id)
        if chat.username:
            return f"https://t.me/{chat.username}"
        else:
            return f"tg://user?id={user_id}"
    except:
        return f"tg://user?id={user_id}"

def send_to_admin(app, lang):
    card = f"🆕 *НОВАЯ ЗАЯВКА #{app['id']}*\n\n"
    card += f"👤 *ФИО:* {app['fio']}\n"
    card += f"📍 *Город:* {app['gorod']}\n"
    card += f"📞 *Телефон:* {app['phone']}\n"
    card += f"📅 *Дата:* {app['date']}\n"
    card += f"🌐 *Язык:* {'Русский' if lang == 'ru' else 'English'}"
    
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📩 Написать кандидату", url=get_user_link(app['user_id'])))
    
    for admin_id in ADMIN_IDS:
        try:
            bot.send_message(admin_id, card, parse_mode="Markdown", reply_markup=kb)
        except:
            pass

@bot.message_handler(commands=['start'])
def start(m):
    cid = m.chat.id
    apps = load_apps()
    has_applied = any(app.get("user_id") == cid for app in apps)
    
    user_data[cid] = {"step": "language", "has_applied": has_applied}
    
    msg = bot.send_message(cid, get_text("ru", "language_prompt"), parse_mode="Markdown", reply_markup=create_language_inline_keyboard())
    user_data[cid]["last_msg_id"] = msg.message_id

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    cid = call.message.chat.id
    data = call.data
    
    if cid not in user_data:
        bot.answer_callback_query(call.id, "Ошибка")
        return
    
    lang = user_data[cid].get("lang", "ru")
    
    # Удаляем предыдущее сообщение
    try:
        bot.delete_message(cid, call.message.message_id)
    except:
        pass
    
    # ===== ВЫБОР ЯЗЫКА =====
    if data == "lang_ru":
        lang = "ru"
        user_data[cid]["lang"] = lang
        user_data[cid]["step"] = "consent"
        
        bot.send_message(cid, get_text(lang, "welcome"), parse_mode="Markdown")
        msg = bot.send_message(cid, get_text(lang, "consent"), parse_mode="Markdown", reply_markup=create_consent_inline_keyboard(lang))
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id, "🇷🇺 Русский")
    
    elif data == "lang_en":
        lang = "en"
        user_data[cid]["lang"] = lang
        user_data[cid]["step"] = "consent"
        
        bot.send_message(cid, get_text(lang, "welcome"), parse_mode="Markdown")
        msg = bot.send_message(cid, get_text(lang, "consent"), parse_mode="Markdown", reply_markup=create_consent_inline_keyboard(lang))
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id, "🇺🇸 English")
    
    # ===== СОГЛАСИЕ =====
    elif data == "consent_yes":
        user_data[cid]["step"] = "apply_ready"
        bot.send_message(cid, get_text(lang, "consent_yes"), parse_mode="Markdown")
        
        msg = bot.send_message(cid, "Выберите действие:", reply_markup=create_apply_inline_keyboard(lang))
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id, "✅ Согласие принято")
    
    elif data == "consent_no":
        user_data[cid]["step"] = "language"
        msg = bot.send_message(cid, get_text(lang, "consent_no"), parse_mode="Markdown", reply_markup=create_retry_inline_keyboard(lang))
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id, "❌ Согласие отклонено")
    
    # ===== START OVER =====
    elif data == "start_over":
        user_data[cid] = {"step": "language", "has_applied": False, "lang": None}
        msg = bot.send_message(cid, get_text("ru", "language_prompt"), parse_mode="Markdown", reply_markup=create_language_inline_keyboard())
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id, "🔄 Начнём заново")
    
    # ===== ПОДАТЬ ЗАЯВКУ =====
    elif data == "apply":
        if user_data[cid].get("has_applied"):
            msg = bot.send_message(cid, get_text(lang, "already_applied"), parse_mode="Markdown", reply_markup=create_menu_inline_keyboard(lang))
            user_data[cid]["last_msg_id"] = msg.message_id
        else:
            user_data[cid]["step"] = "fio"
            msg = bot.send_message(cid, get_text(lang, "ask_fio"), parse_mode="Markdown")
            user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id)
    
    # ===== ГОРЯЧАЯ ЛИНИЯ =====
    elif data == "hotline":
        msg = bot.send_message(cid, get_text(lang, "hotline_text"), parse_mode="Markdown")
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id)
    
    # ===== ИНФОРМАЦИЯ =====
    elif data == "info":
        msg = bot.send_message(cid, get_text(lang, "info_text"), parse_mode="Markdown")
        user_data[cid]["last_msg_id"] = msg.message_id
        bot.answer_callback_query(call.id)

@bot.message_handler(func=lambda m: True)
def handle(m):
    cid = m.chat.id
    if cid not in user_data:
        user_data[cid] = {"step": "language", "has_applied": False}
    
    step = user_data[cid].get("step", "language")
    text = m.text
    lang = user_data[cid].get("lang", "ru")
    
    # Удаляем сообщение пользователя
    try:
        bot.delete_message(cid, m.message_id)
    except:
        pass
    
    # ===== СБОР ЗАЯВКИ =====
    if step == "fio":
        user_data[cid]["fio"] = text
        user_data[cid]["step"] = "city"
        if user_data[cid].get("last_msg_id"):
            try:
                bot.delete_message(cid, user_data[cid]["last_msg_id"])
            except:
                pass
        msg = bot.send_message(cid, get_text(lang, "ask_city"), parse_mode="Markdown")
        user_data[cid]["last_msg_id"] = msg.message_id
        return
    
    if step == "city":
        user_data[cid]["gorod"] = text
        user_data[cid]["step"] = "phone"
        if user_data[cid].get("last_msg_id"):
            try:
                bot.delete_message(cid, user_data[cid]["last_msg_id"])
            except:
                pass
        msg = bot.send_message(cid, get_text(lang, "ask_phone"), parse_mode="Markdown")
        user_data[cid]["last_msg_id"] = msg.message_id
        return
    
    if step == "phone":
        phone = re.sub(r'[^\d]', '', text)
        if len(phone) >= 10:
            user_data[cid]["phone"] = phone
            
            apps = load_apps()
            aid = len(apps) + 1
            app = {
                "id": aid, "user_id": cid,
                "fio": user_data[cid].get("fio", ""),
                "gorod": user_data[cid].get("gorod", ""),
                "phone": user_data[cid].get("phone", ""),
                "status": "На рассмотрении",
                "date": datetime.now().strftime("%d.%m.%Y")
            }
            apps.append(app)
            save_apps(apps)
            send_to_admin(app, lang)
            
            user_data[cid]["has_applied"] = True
            user_data[cid]["step"] = "menu"
            
            if user_data[cid].get("last_msg_id"):
                try:
                    bot.delete_message(cid, user_data[cid]["last_msg_id"])
                except:
                    pass
            
            msg = bot.send_message(cid, get_text(lang, "app_success").replace("{id}", str(aid)), parse_mode="Markdown")
            user_data[cid]["last_msg_id"] = msg.message_id
            
            # Кнопки под сообщением (не исчезают)
            kb = create_menu_inline_keyboard(lang)
            bot.send_message(cid, "Меню:", reply_markup=kb)
        else:
            if user_data[cid].get("last_msg_id"):
                try:
                    bot.delete_message(cid, user_data[cid]["last_msg_id"])
                except:
                    pass
            msg = bot.send_message(cid, get_text(lang, "invalid_phone"), parse_mode="Markdown")
            user_data[cid]["last_msg_id"] = msg.message_id
        return

print("✅ Бот запущен")
bot.infinity_polling()
