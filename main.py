import telebot
from telebot import types
import json
import os
from config import *

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# ================= HELPERS ==================
def load_data():
    if not os.path.exists(DATA_FILE):
        data = {
            "prices": {
                "60UC 💵": 15000,
                "198UC 💵": 45000,
                "325UC 💵 (RP)": 65000,
                "660UC 💵 (RP)": 125000,
                "1800UC 💵": 295000,
                "1850UC 💵 (ERP)": 565000,
                "8100UC 💵": 1145000
            },
            "card": CARD_NUMBER,
            "channel": CHANNEL_LINK,
            "orders": [],
            "users": {}
        }
        save_data(data)
    else:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    return data

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ================= START ==================
@bot.message_handler(commands=['start'])
def start(msg):
    user_id = str(msg.from_user.id)
    data = load_data()
    if user_id not in data["users"]:
        data["users"][user_id] = {"total_orders": 0}
        save_data(data)

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("💵 UC sotib olish", "🧾 Profil", "📰 Yangiliklar")
    if msg.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID]:
        markup.add("👑 Admin panel")
    bot.send_message(msg.chat.id, "👋 Salom! Bu bot orqali PUBG UC sotib olishingiz mumkin!", reply_markup=markup)

# ================= USER PART ==================
@bot.message_handler(func=lambda m: m.text == "💵 UC sotib olish")
def buy_uc(msg):
    data = load_data()
    prices = data["prices"]
    markup = types.InlineKeyboardMarkup()
    for name, price in prices.items():
        markup.add(types.InlineKeyboardButton(f"{name} - {price} so‘m", callback_data=f"buy_{name}"))
    bot.send_message(msg.chat.id, "💰 Qancha UC olmoqchisiz?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def select_id(call):
    uc = call.data.replace("buy_", "")
    bot.send_message(call.message.chat.id, f"🎮 PUBG ID raqamingizni kiriting (UC: {uc})")
    bot.register_next_step_handler(call.message, lambda msg: ask_payment(msg, uc))

def ask_payment(msg, uc):
    ffid = msg.text.strip()
    data = load_data()
    price = data["prices"][uc]
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💳 Click / Payme / Karta", callback_data=f"pay_{uc}_{ffid}"))
    bot.send_message(msg.chat.id, f"💰 {uc} narxi: {price} so‘m\nTo‘lov turini tanlang:", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pay_"))
def payment_process(call):
    _, uc, ffid = call.data.split("_", 2)
    data = load_data()
    price = data["prices"][uc]
    card = data["card"]

    bot.send_message(call.message.chat.id, f"💳 To‘lov uchun karta:\n<code>{card}</code>\n\n💰 {price} so‘m\n\nTo‘lovni amalga oshirib, chek (screenshot)ni yuboring.")
    bot.register_next_step_handler(call.message, lambda msg: send_to_admin(msg, uc, ffid, price))

def send_to_admin(msg, uc, ffid, price):
    if not msg.photo:
        bot.send_message(msg.chat.id, "❌ Iltimos, chekni rasm holatda yuboring.")
        return

    photo_id = msg.photo[-1].file_id
    data = load_data()
    order = {"user_id": msg.from_user.id, "uc": uc, "ffid": ffid, "price": price}
    data["orders"].append(order)
    data["users"][str(msg.from_user.id)]["total_orders"] += 1
    save_data(data)

    for admin in [MASTER_ADMIN_ID, SECOND_ADMIN_ID]:
        bot.send_photo(admin, photo_id, caption=f"🆕 Yangi buyurtma!\n👤 @{msg.from_user.username}\n💵 {uc}\n🎮 PUBG ID: {ffid}\n💰 {price} so‘m")

    bot.send_message(msg.chat.id, "✅ Buyurtmangiz yuborildi, admin tasdiqlaguncha kuting.")

# ================= PROFILE & NEWS ==================
@bot.message_handler(func=lambda m: m.text == "🧾 Profil")
def profile(msg):
    data = load_data()
    user = data["users"].get(str(msg.from_user.id), {"total_orders": 0})
    bot.send_message(msg.chat.id, f"👤 Profil:\n🛍 Jami buyurtmalar: {user['total_orders']} ta")

@bot.message_handler(func=lambda m: m.text == "📰 Yangiliklar")
def news(msg):
    data = load_data()
    link = data.get("channel", CHANNEL_LINK)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📢 Kanalga o‘tish", url=link))
    bot.send_message(msg.chat.id, "📢 So‘nggi yangiliklarni kanalimizda kuzating!", reply_markup=markup)

# ================= ADMIN PANEL ==================
@bot.message_handler(func=lambda m: m.text == "👑 Admin panel" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def admin_panel(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("💰 Narxlarni o‘zgartirish", "💳 Kartani o‘zgartirish")
    markup.add("🔗 Kanal linkini o‘zgartirish", "📦 Buyurtmalar ro‘yxati")
    markup.add("📤 Xabar yuborish", "⬅️ Orqaga")
    bot.send_message(msg.chat.id, "👑 Admin panel", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "⬅️ Orqaga")
def back(msg):
    start(msg)

@bot.message_handler(func=lambda m: m.text == "💰 Narxlarni o‘zgartirish" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def change_prices(msg):
    data = load_data()
    text = "💎 Hozirgi narxlar:\n"
    for name, price in data["prices"].items():
        text += f"{name}: {price} so‘m\n"
    text += "\nYangi narxni yozing shu formatda:\n<code>60UC 💵=16000</code>"
    bot.send_message(msg.chat.id, text)
    bot.register_next_step_handler(msg, save_new_price)

def save_new_price(msg):
    if "=" not in msg.text:
        bot.send_message(msg.chat.id, "❌ Noto‘g‘ri format.")
        return
    key, val = msg.text.split("=")
    key = key.strip()
    val = int(val.strip())
    data = load_data()
    data["prices"][key] = val
    save_data(data)
    bot.send_message(msg.chat.id, f"✅ {key} narxi {val} so‘m qilib o‘zgartirildi.")

@bot.message_handler(func=lambda m: m.text == "💳 Kartani o‘zgartirish" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def change_card(msg):
    bot.send_message(msg.chat.id, "💳 Yangi kartani kiriting (masalan: 8600 **** **** 1234):")
    bot.register_next_step_handler(msg, save_new_card)

def save_new_card(msg):
    new_card = msg.text.strip()
    data = load_data()
    data["card"] = new_card
    save_data(data)
    bot.send_message(msg.chat.id, f"✅ Karta yangilandi: {new_card}")

@bot.message_handler(func=lambda m: m.text == "🔗 Kanal linkini o‘zgartirish" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def change_channel(msg):
    bot.send_message(msg.chat.id, "🔗 Yangi kanal linkini kiriting:")
    bot.register_next_step_handler(msg, save_new_channel)

def save_new_channel(msg):
    new_link = msg.text.strip()
    data = load_data()
    data["channel"] = new_link
    save_data(data)
    bot.send_message(msg.chat.id, f"✅ Kanal linki yangilandi: {new_link}")

@bot.message_handler(func=lambda m: m.text == "📦 Buyurtmalar ro‘yxati" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def order_list(msg):
    data = load_data()
    if not data["orders"]:
        bot.send_message(msg.chat.id, "📭 Hozircha buyurtmalar yo‘q.")
        return
    text = "📦 So‘nggi buyurtmalar:\n"
    for o in data["orders"][-10:]:
        text += f"{o['uc']} | {o['price']} so‘m | PUBG ID: {o['ffid']}\n"
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "📤 Xabar yuborish" and m.from_user.id in [MASTER_ADMIN_ID, SECOND_ADMIN_ID])
def broadcast(msg):
    bot.send_message(msg.chat.id, "📢 Yuboriladigan xabarni kiriting:")
    bot.register_next_step_handler(msg, send_broadcast)

def send_broadcast(msg):
    text = msg.text
    data = load_data()
    users = data["users"].keys()
    count = 0
    for uid in users:
        try:
            bot.send_message(uid, text)
            count += 1
        except:
            pass
    bot.send_message(msg.chat.id, f"✅ Xabar {count} foydalanuvchiga yuborildi.")

# ================= RUN ==================
print("🤖 PUBG UC Bot ishga tushdi...")
bot.infinity_polling()
