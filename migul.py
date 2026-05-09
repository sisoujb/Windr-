import telebot
from telebot import types
import requests

# --- CONFIGURATION ---
TOKEN = "8732759995:AAF5wlNmpOACftBs4CxfGJQskQrMOq0Ox4U"
API_SERVER = "https://windir.onrender.com"
ADMIN_PASSWORD = "RODRI RODRI2019"
SUPPORT_USER = "@FUIP_2017"

bot = telebot.TeleBot(TOKEN)

# Database simulations
authorized_users = set()
user_balances = {}  # Store balances
products = {}       # Store products and prices

# --- KEYBOARDS ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add(types.KeyboardButton("🛍️ Buy keys"), types.KeyboardButton("👤 Account"))
    markup.add(types.KeyboardButton("🚀 Log out"), types.KeyboardButton("🛠️ Manage"))
    markup.add(types.KeyboardButton("📦 Stock"), types.KeyboardButton("🎧 Support"))
    return markup

def manage_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("➕ Add Product", callback_data="add_prod"))
    markup.add(types.InlineKeyboardButton("💰 Set User Balance", callback_data="set_bal"))
    markup.add(types.InlineKeyboardButton("📢 Broadcast", callback_data="broadcast"))
    return markup

# --- HANDLERS ---

@bot.message_handler(commands=['start'])
def welcome(message):
    if message.chat.id not in user_balances:
        # Initializing your balance with 10,000,000$ as requested
        user_balances[message.chat.id] = 10000000.0
        
    if message.chat.id in authorized_users:
        bot.send_message(message.chat.id, "Welcome back!", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, "🔐 Enter PASSWORD to access:")

@bot.message_handler(func=lambda message: message.chat.id not in authorized_users)
def handle_login(message):
    if message.text == ADMIN_PASSWORD:
        authorized_users.add(message.chat.id)
        bot.send_message(message.chat.id, "✅ Authorized!", reply_markup=main_menu())
    else:
        bot.send_message(message.chat.id, "❌ Wrong password.")

@bot.message_handler(func=lambda message: message.text == "👤 Account")
def account_info(message):
    balance = user_balances.get(message.chat.id, 0)
    info = f"👤 User: {message.from_user.first_name}\n💰 Balance: {balance:,}$"
    bot.send_message(message.chat.id, info)

@bot.message_handler(func=lambda message: message.text == "🎧 Support")
def support(message):
    bot.send_message(message.chat.id, f"For assistance, contact our support: {SUPPORT_USER}")

@bot.message_handler(func=lambda message: message.text == "🛠️ Manage")
def show_manage(message):
    bot.send_message(message.chat.id, "Admin Panel:", reply_markup=manage_menu())

@bot.message_handler(func=lambda message: message.text == "🚀 Log out")
def logout(message):
    authorized_users.discard(message.chat.id)
    bot.send_message(message.chat.id, "Logged out.", reply_markup=types.ReplyKeyboardRemove())

# --- API & ACTIONS ---
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    # API Server Sync
    try:
        requests.post(API_SERVER, json={"user": call.from_user.id, "action": call.data})
    except:
        pass

    if call.data == "add_prod":
        bot.send_message(call.message.chat.id, "Send product name and price (Example: VIP_KEY 50)")
    elif call.data == "set_bal":
        bot.send_message(call.message.chat.id, "Send UserID and new balance (Example: 123456 500)")

if __name__ == "__main__":
    bot.infinity_polling()
