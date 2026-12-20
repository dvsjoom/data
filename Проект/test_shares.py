from moex import get_share_count

for ticker in ["GAZP", "SBER", "SBERP", "LKOH"]:
    shares = get_share_count(ticker)

    print(f"{ticker}: {shares:,}" if shares else f"{ticker}: не найдено")
