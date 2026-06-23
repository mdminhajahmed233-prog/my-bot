from telebot import types

CHANNELS = [
    {"id": -1003889793610, "link": "https://t.me/SS_TM_SHANTO_4"},
    {"id": -1004309772642, "link": "https://t.me/+ZWI7i1K8ZQ00YzRl"}
]

def check_sub(bot, uid):
    for channel in CHANNELS:
        try:
            status = bot.get_chat_member(channel["id"], uid).status
            if status not in ['member', 'administrator', 'creator']:
                return False
        except:
            return False
    return True

def show_buttons(bot, uid):
    markup = types.InlineKeyboardMarkup()
    for channel in CHANNELS:
        markup.add(types.InlineKeyboardButton("📢 চ্যানেলে জয়েন করুন", url=channel["link"]))
    markup.add(types.InlineKeyboardButton("✅ আমি জয়েন করেছি", callback_data="check_join"))
    bot.send_message(uid, "⚠️ সার্ভিস পাওয়ার জন্য সব চ্যানেলে জয়েন করুন:", reply_markup=markup)

