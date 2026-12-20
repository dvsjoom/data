from analytics import *
from companies import search_company
from moex import *
from parser import *

REPORT_PATH = "sber_report.pdf"

SHARES = {
    "SBER": 21_586_948_000,
    "SBERP": 1_000_000_000
}

LUKOIL_REPORT_PATH = "report.pdf"

LUKOIL_SHARES = {
    "LKOH": 692_865_762
}


def print_bank_report(assets, equity, profit, market_cap, metrics, conclusion):
    print("\n")
    print("=" * 55)
    print("              FinScope — АНАЛИТИЧЕСКИЙ ОТЧЁТ")
    print("                    Компания: Сбербанк")
    print("=" * 55)

    print("\n1. ФИНАНСОВОЕ СОСТОЯНИЕ")
    print("-" * 55)
    print(f"Активы:                 {assets[0]:,.1f} млрд руб.")
    print(f"Собственный капитал:    {equity[0]:,.1f} млрд руб.")
    print(f"Чистая прибыль:         {profit[0]:,.1f} млрд руб.")

    print("\n2. РЫНОЧНЫЕ ДАННЫЕ")
    print("-" * 55)
    print(f"Рыночная капитализация: {market_cap / 1e12:.2f} трлн руб.")

    print("\n3. ФИНАНСОВЫЕ КОЭФФИЦИЕНТЫ")
    print("-" * 55)
    print(f"ROE:                    {metrics['roe']:.2f}%")
    print(f"P/E:                    {metrics['pe']:.2f}")
    print(f"P/B:                    {metrics['pb']:.2f}")

    print("\n4. ИНТЕРПРЕТАЦИЯ ПОКАЗАТЕЛЕЙ")
    print("-" * 55)
    print(
        f"ROE показывает доходность собственного капитала. "
        f"Значение {metrics['roe']:.2f}% означает, что на "
        f"каждые 100 рублей среднего капитала приходится "
        f"{metrics['roe']:.2f} руб. чистой прибыли."
    )

    print(
        f"\nP/E показывает соотношение рыночной капитализации "
        f"и годовой чистой прибыли. Значение: {metrics['pe']:.2f}."
    )

    print(
        f"\nP/B показывает соотношение рыночной капитализации "
        f"и собственного капитала. Значение: {metrics['pb']:.2f}."
    )

    print("\n" + "=" * 55)
    print("Отчёт сформирован на основе финансовой отчётности")
    print("за 2025 год и актуальных рыночных котировок.")
    print("=" * 55)
    print("\n5. АНАЛИТИЧЕСКОЕ ЗАКЛЮЧЕНИЕ")
    print("-" * 55)

    for sentence in conclusion:
        print(sentence)


def analyze_lukoil():
    print("\nFinScope — анализ Лукойла")
    print("=" * 45)

    text = extract_text(LUKOIL_REPORT_PATH)
    revenue = extract_row_values(
        text,
        "Выручка"
    )

    net_income = extract_row_values(
        text,
        "(Чистый убыток) чистая прибыль"
    )

    operating_cash_flow = extract_row_values(
        text,
        "Чистые денежные средства, полученные от операционной деятельности"
    )

    capex = extract_row_values(
        text,
        "Капитальные затраты"
    )

    if not all([
        revenue,
        net_income,
        operating_cash_flow,
        capex
    ]):
        print("\nНе удалось извлечь все финансовые показатели.")
        print("Выручка:", revenue)
        print("Чистая прибыль:", net_income)
        print("Операционный денежный поток:", operating_cash_flow)
        print("Капитальные затраты:", capex)
        return

    index = 0

    fcf = operating_cash_flow[index] + capex[index]

    total_market_cap = 0

    print("\nРыночные данные")

    for ticker, shares in LUKOIL_SHARES.items():
        data = get_share_price(ticker)

        if not data or data.get("LAST") is None:
            print(f"Не удалось получить котировку {ticker}.")
            return

        price = data["LAST"]
        market_cap = price * shares
        total_market_cap += market_cap

        print(f"\nТикер: {ticker}")
        print(f"Цена акции: {price} руб.")
        print(f"Капитализация: {market_cap:,.0f} руб.")
        print(f"Время обновления: {data.get('UPDATETIME')}")

    market_cap_mln = total_market_cap / 1_000_000

    metrics = calculate_metrics(
        revenue[index],
        net_income[index],
        fcf,
        market_cap_mln
    )

    conclusion = generate_company_conclusion(metrics)

    print("\n" + "=" * 55)
    print("              FinScope — АНАЛИТИЧЕСКИЙ ОТЧЁТ")
    print("                    Компания: Лукойл")
    print("=" * 55)

    print("\n1. ФИНАНСОВОЕ СОСТОЯНИЕ")
    print("-" * 55)
    print(f"Выручка:                {revenue[index]:,.0f} млн руб.")
    print(f"Чистая прибыль:         {net_income[index]:,.0f} млн руб.")
    print(f"Операционный денежный поток: {operating_cash_flow[index]:,.0f} млн руб.")
    print(f"Капитальные затраты:    {capex[index]:,.0f} млн руб.")
    print(f"Свободный денежный поток: {fcf:,.0f} млн руб.")

    print("\n2. РЫНОЧНЫЕ ДАННЫЕ")
    print("-" * 55)
    print(f"Рыночная капитализация: {total_market_cap / 1e12:.2f} трлн руб.")

    print("\n3. ФИНАНСОВЫЕ КОЭФФИЦИЕНТЫ")
    print("-" * 55)

    if metrics["profit_margin"] is not None:
        print(f"Рентабельность продаж:  {metrics['profit_margin']:.2f}%")

    if metrics["pe"] is not None:
        print(f"P/E:                    {metrics['pe']:.2f}")
    else:
        print("P/E:                    Не рассчитывается")

    if metrics["p_fcf"] is not None:
        print(f"P/FCF:                  {metrics['p_fcf']:.2f}")
    else:
        print("P/FCF:                  Не рассчитывается")

    print("\n4. АНАЛИТИЧЕСКОЕ ЗАКЛЮЧЕНИЕ")
    print("-" * 55)

    for sentence in conclusion:
        print(sentence)


def main():
    print("FinScope — анализ публичных компаний")
    print("=" * 45)

    company = input("\nВведите название компании: ")

    companies = search_company(company)

    if not companies:
        print("\nАкции компании на MOEX не найдены.")
        return

    print("\nНайденные акции:")

    for item in companies:
        print(f"Компания: {item['name']}")
        print(f"Тикер: {item['ticker']}")
        print(f"Тип: {item['type']}")
        print("-" * 30)

    tickers = [item["ticker"] for item in companies]

    if "LKOH" in tickers:
        analyze_lukoil()
        return

    if "SBER" not in tickers:
        print("\nДля этой компании анализ пока не реализован.")
        return

    print("\nПереходим к анализу Сбербанка...")

    text = extract_text(REPORT_PATH)

    assets = extract_sber_balance(text, "ИТОГО АКТИВОВ")
    equity = extract_sber_balance(text, "ИТОГО СОБСТВЕННЫХ СРЕДСТВ")
    profit = extract_sber_profit(text)

    if not assets or not equity or not profit:
        print("\nНе удалось извлечь все показатели.")
        return

    index = 0
    total_market_cap = 0

    print("\nРыночные данные")

    for ticker, shares in SHARES.items():
        data = get_share_price(ticker)

        if not data or data.get("LAST") is None:
            print(f"Не удалось получить котировку {ticker}.")
            return

        price = data["LAST"]
        market_cap = price * shares
        total_market_cap += market_cap

        print(f"\nТикер: {ticker}")
        print(f"Цена акции: {price} руб.")
        print(f"Количество акций: {shares:,}")
        print(f"Капитализация: {market_cap:,.0f} руб.")
        print(f"Время обновления: {data.get('UPDATETIME')}")

    market_cap_bln = total_market_cap / 1_000_000_000

    metrics = calculate_bank_metrics(
        profit[index],
        equity[index],
        equity[index + 1],
        market_cap_bln
    )

    conclusion = generate_bank_conclusion(metrics)

    print_bank_report(
        assets,
        equity,
        profit,
        total_market_cap,
        metrics,
        conclusion
    )


if __name__ == "__main__":
    main()

from reports import download_report

download_report(
    "https://www.e-disclosure.ru/portal/FileLoad.ashx?Fileid=1912839",
    "SBER",
    2025
)
# TODO: Общий алгоритм для всех компаний
# TODO: Скачивание отчетностей
# TODO: Получение количества акций в обороте
