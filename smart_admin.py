proxy_stock = []

def is_valid_trx(trxid):
    return len(str(trxid)) >= 10

def get_proxy():
    if proxy_stock:
        return proxy_stock.pop(0)
    return None

