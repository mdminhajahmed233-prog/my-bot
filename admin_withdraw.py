from telebot import types

def send_withdraw_request(bot, OWNER_ID, uid, method, number, current_balance, val):
    msg = (f"🔔 নতুন উইথড্র রিকোয়েস্ট!\n\n"
           f"👤 ইউজার আইডি: {uid}\n"
           f"💰 বর্তমান ব্যালেন্স: {current_balance} টাকা\n"
           f"💸 উইথড্র অ্যামাউন্ট: {val} টাকা\n"
           f"💳 মাধ্যম: {method}\n"
           f"📞 নাম্বার: {number}")
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ এপ্রুভ", callback_data=f"app_{uid}_{val}"),
               types.InlineKeyboardButton("❌ রিজেক্ট", callback_data=f"rej_{uid}_{val}"))
    
    bot.send_message(OWNER_ID, msg, reply_markup=markup)

def request_trx_id(bot, OWNER_ID, t_uid):
    bot.send_message(OWNER_ID, "✅ এপ্রুভ করছেন! ট্রানজেকশন আইডি দিন:")

def request_reject_reason(bot, OWNER_ID, t_uid):
    bot.send_message(OWNER_ID, "❌ রিজেক্ট করছেন! কারণ লিখুন:")

