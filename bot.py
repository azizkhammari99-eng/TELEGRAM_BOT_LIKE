import requests
import telebot

# ------------------ Settings ------------------
BOT_TOKEN = "8253358896:AAHdIAODdQRCRKEDi2dXCa_CfrwysB5aY9A"
bot = telebot.TeleBot(BOT_TOKEN)  # ✅ هذا هو الصحيح

# Allowed groups
ALLOWED_GROUP_ID = [-1002766586918]

API_URL = 'https://ff.mlbbai.com/like/?key=emon&uid={uid}'

# ------------------ /like command ------------------
@bot.message_handler(commands=["like"])
def like_cmd(message):
    if message.chat.id not in ALLOWED_GROUP_ID:
        bot.reply_to(message, "⚠️ This bot is not allowed in this group.")
        return

    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "⚠️ Please provide the UID after the command, e.g., /like 123456789")
        return

    uid = args[1]
    url = API_URL.format(uid=uid)

    # Initial waiting message
    waiting_msg = bot.reply_to(message, "⏳ Sending likes...")

    try:
        response = requests.get(url, timeout=10)
    except Exception as e:
        bot.edit_message_text(f"❌ API connection error:\n{e}",
                              chat_id=waiting_msg.chat.id,
                              message_id=waiting_msg.message_id)
        return

    if response.status_code != 200:
        bot.edit_message_text("❌ Failed to connect to the API.",
                              chat_id=waiting_msg.chat.id,
                              message_id=waiting_msg.message_id)
        return

    try:
        data = response.json()
    except ValueError:
        bot.edit_message_text("❌ Failed to read API response (invalid JSON).",
                              chat_id=waiting_msg.chat.id,
                              message_id=waiting_msg.message_id)
        return

    if all(k in data for k in ["LikesbeforeCommand", "LikesafterCommand", "LikesGivenByAPI", "PlayerNickname", "UID"]):
        reply_msg = (
            "⚡️ Likes sent successfully\n\n"
            "👤 Player ➜ {}\n"
            "❤️ Likes Before ➜ {}\n"
            "💖 Likes After ➜ {}\n"
            "📊 Likes Added ➜ {}"
        ).format(
            data['PlayerNickname'],
            data['LikesbeforeCommand'],
            data['LikesafterCommand'],
            data['LikesGivenByAPI']
        )
        bot.edit_message_text(reply_msg,
                              chat_id=waiting_msg.chat.id,
                              message_id=waiting_msg.message_id)
    else:
        bot.edit_message_text(f"❌ Data error: {data}",
                              chat_id=waiting_msg.chat.id,
                              message_id=waiting_msg.message_id)

# ------------------ Start the bot ------------------
print("✅ Bot is running now...")
bot.polling(none_stop=True)