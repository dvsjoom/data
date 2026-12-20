def calculate_metrics(revenue, net_income, fcf, market_cap):
    results = {}

    # Рентабельность продаж
    if revenue is not None and net_income is not None and revenue > 0:
        results["profit_margin"] = net_income / revenue * 100
    else:
        results["profit_margin"] = None

    # P/E
    if net_income is not None and market_cap is not None and net_income > 0:
        results["pe"] = market_cap / net_income
    else:
        results["pe"] = None

    # P/FCF
    if fcf is not None and market_cap is not None and fcf > 0:
        results["p_fcf"] = market_cap / fcf
    else:
        results["p_fcf"] = None

    return results


def calculate_bank_metrics(profit, equity, previous_equity, market_cap):
    # ROE
    if (
            profit is not None
            and equity is not None
            and previous_equity is not None
            and (equity + previous_equity) / 2 > 0
    ):
        average_equity = (equity + previous_equity) / 2
        roe = profit / average_equity * 100
    else:
        roe = None

    # P/E
    if profit is not None and market_cap is not None and profit > 0:
        pe = market_cap / profit
    else:
        pe = None

    # P/B
    if equity is not None and market_cap is not None and equity > 0:
        pb = market_cap / equity
    else:
        pb = None

    return {
        "roe": roe,
        "pe": pe,
        "pb": pb
    }


def generate_bank_conclusion(metrics):
    roe = metrics["roe"]
    pe = metrics["pe"]
    pb = metrics["pb"]

    conclusion = []

    if roe is not None:
        if roe >= 20:
            conclusion.append(
                "Банк демонстрирует высокую рентабельность собственного капитала."
            )
        elif roe >= 10:
            conclusion.append(
                "Рентабельность собственного капитала находится на умеренном уровне."
            )
        else:
            conclusion.append(
                "Рентабельность собственного капитала находится на относительно низком уровне."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать коэффициент ROE."
        )

    if pe is not None:
        if pe < 5:
            conclusion.append(
                "Низкое значение P/E указывает на то, что рынок оценивает прибыль банка относительно невысоко."
            )
        elif pe <= 10:
            conclusion.append(
                "Значение P/E находится на умеренном уровне."
            )
        else:
            conclusion.append(
                "Рыночная оценка прибыли банка относительно высокая."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать коэффициент P/E."
        )

    if pb is not None:
        if pb < 1:
            conclusion.append(
                "Акции торгуются ниже балансовой стоимости собственного капитала. "
                "Это может свидетельствовать о недооценке, однако требует дополнительного анализа."
            )
        else:
            conclusion.append(
                "Рыночная стоимость банка превышает балансовую стоимость его капитала."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать коэффициент P/B."
        )

    conclusion.append(
        "Для более полной оценки необходимо учитывать динамику финансовых показателей, "
        "качество активов и риски банковской деятельности."
    )

    return conclusion


def generate_company_conclusion(metrics):
    profit_margin = metrics["profit_margin"]
    pe = metrics["pe"]
    p_fcf = metrics["p_fcf"]

    conclusion = []

    if profit_margin is not None:
        if profit_margin >= 10:
            conclusion.append(
                "Компания демонстрирует высокую рентабельность продаж."
            )
        elif profit_margin > 0:
            conclusion.append(
                "Рентабельность продаж находится на умеренном уровне."
            )
        else:
            conclusion.append(
                "Компания работает с убытком, рентабельность продаж отрицательная."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать рентабельность продаж."
        )

    if pe is not None:
        if pe < 10:
            conclusion.append(
                "Низкое значение P/E указывает на относительно невысокую "
                "оценку прибыли рынком."
            )
        elif pe <= 20:
            conclusion.append(
                "Значение P/E находится на умеренном уровне."
            )
        else:
            conclusion.append(
                "Рыночная оценка прибыли компании относительно высокая."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать коэффициент P/E."
        )

    if p_fcf is not None:
        if p_fcf < 20:
            conclusion.append(
                "P/FCF находится ниже 20, что может указывать "
                "на привлекательную оценку свободного денежного потока."
            )
        else:
            conclusion.append(
                "P/FCF превышает 20, что говорит о высокой оценке "
                "свободного денежного потока рынком."
            )
    else:
        conclusion.append(
            "Не удалось рассчитать коэффициент P/FCF."
        )

    conclusion.append(
        "Для более полной оценки необходимо учитывать динамику "
        "финансовых показателей, долговую нагрузку и отраслевые риски."
    )

    return conclusion


def calculate_free_cash_flow(operating_cash_flow, capital_expenditures):
    if operating_cash_flow is None or capital_expenditures is None:
        return None

    return operating_cash_flow - abs(capital_expenditures)


def normalize_money(value, currency, unit):
    if value is None:
        return None

    if currency != "RUB":
        raise ValueError(
            f"Неподдерживаемая валюта: {currency}"
        )

    multipliers = {
        "RUB": 1 / 1_000_000_000,
        "thousand": 1 / 1_000_000,
        "million": 1 / 1_000,
        "billion": 1
    }

    if unit not in multipliers:
        raise ValueError(
            f"Неизвестная единица измерения: {unit}"
        )

    return value * multipliers[unit]


def normalize_financial_data(data):
    fields = [
        "revenue",
        "net_income",
        "total_assets",
        "equity",
        "operating_cash_flow",
        "capital_expenditures",
        "free_cash_flow"
    ]

    for field in fields:
        values = data.get(field)

        if values is None:
            data[field] = [None, None]
            continue

        normalized = []

        for item in values:
            if item is None:
                normalized.append(None)
                continue

            normalized.append(
                normalize_money(
                    value=item["value"],
                    currency=item["currency"],
                    unit=item["unit"]
                )
            )

        data[field] = normalized

    data["currency"] = "RUB"
    data["unit"] = "billion"

    return data
