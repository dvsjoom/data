import requests

BASE_URL = "https://iss.moex.com/iss"


def calculate_market_cap(price, shares):
    return price * shares


def get_share_count(ticker):
    url = (
        f"{BASE_URL}/engines/stock/markets/shares/"
        f"boards/TQBR/securities/{ticker}.json"
    )

    params = {
        "iss.meta": "off",
        "iss.only": "securities",
        "securities.columns": "SECID,ISSUESIZE"
    }

    response = requests.get(
        url,
        params=params,
        verify=False,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()
    securities = data.get("securities", {}).get("data", [])

    if not securities:
        return None

    columns = data["securities"]["columns"]
    security = dict(zip(columns, securities[0]))

    shares = security.get("ISSUESIZE")

    if shares is None:
        return None

    return int(shares)


def get_share_price(ticker):
    url = (
        f"{BASE_URL}/engines/stock/markets/"
        f"shares/boards/TQBR/securities/{ticker}.json"
    )

    params = {
        "iss.meta": "off",
        "iss.only": "marketdata",
        "marketdata.columns": "SECID,BOARDID,LAST,UPDATETIME,TRADINGSTATUS"
    }

    for attempt in range(3):
        try:
            response = requests.get(
                url,
                params=params,
                verify=False,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()["marketdata"]

            if not data["data"]:
                return None

            columns = data["columns"]
            values = data["data"][0]

            return dict(zip(columns, values))

        except requests.exceptions.RequestException as error:
            print(
                f"Ошибка получения {ticker}, "
                f"попытка {attempt + 1}: {error}"
            )

    return None
