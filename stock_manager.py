proxy_stock = [] 

def add_stock(new_proxies):
    global proxy_stock
    proxy_stock.extend(new_proxies)
    return len(proxy_stock)

def get_next_proxy():
    if proxy_stock:
        return proxy_stock.pop(0)
    return None

def check_stock():
    return len(proxy_stock)

def notify_all_users(bot, user_list):
    for uid in user_list:
        try:
            bot.send_message(uid, "🎉 নতুন প্রক্সি স্টক আপডেট হয়েছে!")
        except:
            pass

