def calculate_metrics(revenue, net_income, fcf, market_cap):
    results = {}

    # Рентабельность продаж
    if revenue > 0:
        results["profit_margin"] = net_income / revenue * 100
    else:
        results["profit_margin"] = None

    # P/E
    if net_income > 0:
        results["pe"] = market_cap / net_income
    else:
        results["pe"] = None

    # P/FCF
    if fcf > 0:
        results["p_fcf"] = market_cap / fcf
    else:
        results["p_fcf"] = None

    return results



def calculate_bank_metrics(profit, equity, previous_equity, market_cap):
    average_equity = (equity + previous_equity) / 2

    roe = profit / average_equity * 100 if average_equity > 0 else None
    pe = market_cap / profit if profit > 0 else None
    pb = market_cap / equity if equity > 0 else None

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

    if pb < 1:
        conclusion.append(
            "Акции торгуются ниже балансовой стоимости собственного капитала. "
            "Это может свидетельствовать о недооценке, однако требует дополнительного анализа."
        )
    else:
        conclusion.append(
            "Рыночная стоимость банка превышает балансовую стоимость его капитала."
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
            "P/E не рассчитывается, поскольку компания получила убыток."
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
            "P/FCF не рассчитывается, поскольку свободный денежный поток "
            "не является положительным."
        )

    conclusion.append(
        "Для более полной оценки необходимо учитывать динамику "
        "финансовых показателей, долговую нагрузку и отраслевые риски."
    )

    return conclusion
