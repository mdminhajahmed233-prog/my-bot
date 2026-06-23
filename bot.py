import telebot
from telebot import types
import smart_admin
import force_sub

TOKEN = '8686820836:AAE4b886zx49ReSuNQXWGo4dW4w6yUH1Oyo'
bot = telebot.TeleBot(TOKEN)
OWNER_ID = '8567536100'

# --- এডমিন কন্ট্রোল প্যানেল ---
PROXY_NAME = "OWL PROXY"
PROXY_PRICE = "130"
BKASH_NUMBER = "01344088743"
NAGAD_NUMBER = "01568798859"

# ডেটাবেস (সিম্পল ডিকশনারি)
user_balances = {} 
pending_withdraws = {}
referral_data = {}
referred_count = {}
success_withdraws = {}
failed_withdraws = {}
total_ref_earned = {}
has_purchased = {} 

def init_user(uid):
    if uid not in user_balances:
        user_balances[uid] = 0
        pending_withdraws[uid] = 0
        referred_count[uid] = 0
        success_withdraws[uid] = 0
        failed_withdraws[uid] = 0
        total_ref_earned[uid] = 0
        has_purchased[uid] = False

@bot.message_handler(commands=['start'])
def start(message):
    uid = message.chat.id
    name = message.from_user.first_name
    
    if not force_sub.check_sub(bot, uid):
        force_sub.show_buttons(bot, uid)
        return
    
    init_user(uid)
    
    args = message.text.split()
    if len(args) > 1 and uid not in referral_data:
        try:
            referrer = int(args[1])
            if referrer != uid: referral_data[uid] = referrer
        except: pass
    
    welcome_text = (f"আসসালামু আলাইকুম, {name}! 👋\n\n"
                    f"স্বাগতম আমাদের শপে! 🛍️\n\n"
                    f"আমাদের শপে বর্তমানে খুবই কম দামে ভালো প্রক্সি বিক্রি করা হচ্ছে। "
                    f"যেগুলো মূলত হোয়াটসঅ্যাপ এবং ফেসবুকের ওটিপির জন্য 💯 সেরা কাজ করছে।\n\n"
                    f"বর্তমানে খুবই ভালো রেসপন্স পাওয়া যাচ্ছে, ৫০টি ওটিপি মারলে কমপক্ষে ৪০টি ওটিপি রিসিভ হচ্ছে! ✅\n\n"
                    f"বর্তমানে যে প্রক্সিগুলো এভেলেবেল আছে, যেকোনো আইপি আপনার নিজের পার্সোনাল আইপি করে দেওয়া হবে। "
                    f"আপনি পার্সোনাল ভাবে ইউজ করতে পারবেন। 🌐\n\n"
                    f"নিচের মেনু থেকে আপনার প্রয়োজনীয় সার্ভিসটি সিলেক্ট করে নিন। 👇")

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🌐 প্রক্সি কিনুন", "💸 উইথড্র", "💰 ব্যালেন্স", "👥 রেফারেল", "📞 সাপোর্ট")
    bot.send_message(uid, welcome_text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data != "check_join")
def callback_handler(call):
    uid = call.message.chat.id
    
    if call.data == "select_owl":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("বিকাশ", callback_data="pay_bkash"),
                   types.InlineKeyboardButton("নগদ", callback_data="pay_nogad"))
        bot.edit_message_text(f"{PROXY_NAME} - {PROXY_PRICE} টাকা\nপেমেন্ট মেথড নির্বাচন করুন:", uid, call.message.message_id, reply_markup=markup)
    
    elif call.data in ["pay_bkash", "pay_nogad"]:
        method = "bKash" if call.data == "pay_bkash" else "Nagad"
        number = BKASH_NUMBER if call.data == "pay_bkash" else NAGAD_NUMBER
        
        msg_text = (f"💳 {method} Payment\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"Package     : {PROXY_NAME}\n"
                    f"Amount      : {PROXY_PRICE}৳\n"
                    f"Send To     : `{number}`\n\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"⚠️ Important: শুধুমাত্র Send Money করুন。\n"
                    f"Payment/Cash Out অপশন ব্যবহার করবেন না。\n"
                    f"এই নম্বার Personal account, তাই Send Money প্রযোজ্য。\n"
                    f"━━━━━━━━━━━━━━━━━━")
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("✅ আমি পেমেন্ট করেছি", callback_data=f"conf_pay_{call.data}"))
        bot.edit_message_text(msg_text, uid, call.message.message_id, reply_markup=markup, parse_mode="Markdown")

    elif call.data.startswith("conf_pay_"):
        bot.send_message(uid, "ধন্যবাদ! আপনার ট্রানজেকশন আইডি (TRXID) দিন:")
        bot.register_next_step_handler(call.message, process_trx)

    elif call.data.startswith(("buyapp_", "buyrej_")):
        action, t_uid = call.data.split("_")
        t_uid = int(t_uid)
        
        if action == "buyapp":
            msg = bot.send_message(OWNER_ID, "ইউজারকে প্রক্সি ডিটেইলস লিখে দিন:")
            bot.register_next_step_handler(msg, lambda m: send_proxy_and_bonus(t_uid, m.text))
        else:
            msg = bot.send_message(OWNER_ID, "রিজেক্ট করার কারণ লিখুন:")
            bot.register_next_step_handler(msg, lambda m: bot.send_message(t_uid, f"❌ পেমেন্ট রিজেক্ট হয়েছে!\nকারণ: {m.text}"))
        bot.edit_message_text("✅ পেমেন্ট রিভিউ সম্পন্ন।", call.message.chat.id, call.message.message_id)

    elif call.data.startswith("w_"):
        method = call.data.split("_")[1]
        msg = bot.send_message(uid, f"{method.upper()} নাম্বারটি দিন:")
        bot.register_next_step_handler(msg, ask_amount, method)
    elif call.data.startswith("conf_"):
        confirm_withdraw(call)
    elif call.data.startswith(("app_", "rej_")):
        admin_action(call)
    elif call.data.startswith("sup_"):
        support_type_logic(call)
    elif call.data.startswith("rep_"):
        ask_reply(call)

def process_trx(message):
    uid = message.chat.id
    trxid = message.text
    
    if not smart_admin.is_valid_trx(trxid):
        bot.send_message(uid, "❌ ভুল ট্রানজেকশন আইডি! সঠিক ১০ অক্ষরের ট্রানজেকশন আইডি দিন।")
        return
    
    bot.send_message(uid, "📩 প্রুফ পাঠানোর পর আপনার রিকোয়েস্ট Admin review-তে গেছে। দয়া করে অপেক্ষা করুন।")
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ এপ্রুভ ও প্রক্সি দিন", callback_data=f"buyapp_{uid}"), 
               types.InlineKeyboardButton("❌ রিজেক্ট", callback_data=f"buyrej_{uid}"))
    bot.send_message(OWNER_ID, f"🔔 নতুন প্রক্সি অর্ডার!\nইউজার: {uid}\nTRXID: {trxid}", reply_markup=markup)
    
def send_proxy_and_bonus(uid, proxy_details):
    formatted_message = f"✅ আপনার পেমেন্ট সফল হয়েছে!\n\nপ্রক্সি ডিটেইলস:\n```\n{proxy_details}\n```"
    bot.send_message(uid, formatted_message, parse_mode="Markdown")
    
    if uid in referral_data and not has_purchased.get(uid, False):
        referrer = referral_data[uid]
        user_balances[referrer] = user_balances.get(referrer, 0) + 5
        total_ref_earned[referrer] = total_ref_earned.get(referrer, 0) + 5
        referred_count[referrer] = referred_count.get(referrer, 0) + 1
        try:
            bot.send_message(referrer, "🎉 রেফারেল বোনাস ৫ টাকা পেয়েছেন!")
        except:
            pass
        has_purchased[uid] = True

@bot.message_handler(func=lambda message: message.text == "💰 ব্যালেন্স")
def check_balance(message):
    uid = message.chat.id
    init_user(uid)
    msg = (f"📊 **আপনার অ্যাকাউন্টের বিস্তারিত:**\n\n"
           f"💰 বর্তমান ব্যালেন্স: {user_balances[uid]} টাকা\n"
           f"⏳ পেন্ডিং উইথড্র: {pending_withdraws[uid]} টি\n"
           f"✅ সফল উইথড্র: {success_withdraws[uid]} টি\n"
           f"❌ ব্যর্থ উইথড্র: {failed_withdraws[uid]} টি\n"
           f"👥 মোট রেফার করেছেন: {referred_count.get(uid, 0)} জনকে\n"
           f"💸 রেফারেল থেকে আয়: {total_ref_earned.get(uid, 0)} টাকা")
    bot.send_message(uid, msg, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "👥 রেফারেল")
def referral_info(message):
    uid = message.chat.id
    ref_link = f"https://t.me/{bot.get_me().username}?start={uid}"
    bot.send_message(uid, f"👥 আপনার রেফারেল লিংক:\n`{ref_link}`\n\nবন্ধু প্রক্সি কিনলে আপনি ৫ টাকা বোনাস পাবেন!", parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "🌐 প্রক্সি কিনুন")
def buy_proxy(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(PROXY_NAME, callback_data="select_owl"))
    bot.send_message(message.chat.id, "বর্তমানে এভেলেবেল:", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "💸 উইথড্র")
def withdraw_request(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("বিকাশ", callback_data="w_bkash"),
               types.InlineKeyboardButton("নগদ", callback_data="w_nogad"))
    bot.send_message(message.chat.id, "পেমেন্ট মাধ্যম নির্বাচন করুন:", reply_markup=markup)

def ask_amount(message, method):
    uid = message.chat.id
    number = message.text
    markup = types.InlineKeyboardMarkup(row_width=2)
    amounts = ["50", "100", "150", "200", "250", "300", "ALL"]
    buttons = [types.InlineKeyboardButton(f"৳{amt}", callback_data=f"conf_{amt}_{method}_{number}") for amt in amounts]
    markup.add(*buttons)
    bot.send_message(uid, f"✅ নাম্বার: {number}\nঅ্যামাউন্ট সিলেক্ট করুন:", reply_markup=markup)

def confirm_withdraw(call):
    try:
        _, amt, method, number = call.data.split("_")
        uid = call.message.chat.id
        val = user_balances[uid] if amt == "ALL" else int(amt)
        if val < 50 or val > user_balances[uid]:
            bot.answer_callback_query(call.id, "ব্যালেন্স অপর্যাপ্ত!")
            return
        user_balances[uid] -= val
        pending_withdraws[uid] += 1
        bot.send_message(OWNER_ID, f"🔔 উইথড্র রিকোয়েস্ট!\nইউজার: {uid}\nমাধ্যম: {method}\nনাম্বার: {number}\nঅ্যামাউন্ট: {val} টাকা", reply_markup=owner_admin_markup(uid, val))
        bot.edit_message_text("✅ রিকোয়েস্ট পেন্ডিং-এ রাখা হয়েছে।", uid, call.message.message_id)
    except: bot.answer_callback_query(call.id, "ত্রুটি হয়েছে!")

def owner_admin_markup(user_id, val):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ এপ্রুভ", callback_data=f"app_{user_id}_{val}"), types.InlineKeyboardButton("❌ রিজেক্ট", callback_data=f"rej_{user_id}_{val}"))
    return markup

def admin_action(call):
    action, t_uid, val = call.data.split("_")
    t_uid = int(t_uid)
    if action == "app":
        bot.send_message(t_uid, "✅ আপনার উইথড্র এপ্রুভ হয়েছে!"); pending_withdraws[t_uid] -= 1; success_withdraws[t_uid] = success_withdraws.get(t_uid, 0) + 1
    else:
        user_balances[t_uid] += int(val); pending_withdraws[t_uid] -= 1; failed_withdraws[t_uid] = failed_withdraws.get(t_uid, 0) + 1; bot.send_message(t_uid, "❌ উইথড্র রিজেক্ট হয়েছে।")
    bot.edit_message_text("✅ অ্যাকশন সম্পন্ন।", call.message.chat.id, call.message.message_id)

@bot.message_handler(func=lambda message: message.text == "📞 সাপোর্ট")
def support_menu(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("❌ উইথড্র সমস্যা", callback_data="sup_withdraw"), types.InlineKeyboardButton("📝 অন্যান্য সমস্যা", callback_data="sup_other"))
    bot.send_message(message.chat.id, "আপনি কিসের সমস্যায় আছেন?", reply_markup=markup)

def support_type_logic(call):
    type_name = "উইথড্র সমস্যা" if call.data == "sup_withdraw" else "অন্যান্য সমস্যা"
    msg = bot.send_message(call.message.chat.id, f"আপনার {type_name} টি বিস্তারিত লিখুন:")
    bot.register_next_step_handler(msg, lambda m: bot.send_message(OWNER_ID, f"📩 সাপোর্ট রিকোয়েস্ট (User: {call.message.chat.id}):\n{m.text}"))

def ask_reply(call):
    target_uid = call.data.split("_")[1]
    msg = bot.send_message(OWNER_ID, "ইউজারকে কী রিপ্লাই দিবেন?")
    bot.register_next_step_handler(msg, lambda m: bot.send_message(target_uid, f"📩 এডমিন রিপ্লাই:\n{m.text}"))
    
@bot.callback_query_handler(func=lambda call: call.data == "check_join")
def handle_check_join(call):
    uid = call.message.chat.id
    if force_sub.check_sub(bot, uid):
        bot.delete_message(uid, call.message.message_id)
        bot.send_message(uid, "✅ ধন্যবাদ! এখন আপনি বট ব্যবহার করতে পারবেন।")
        start(call.message)
    else:
        bot.answer_callback_query(call.id, "❌ আপনি এখনো চ্যানেল বা গ্রুপে জয়েন করেননি!", show_alert=True)

bot.polling(none_stop=True)

