import requests

def search_company(name):
    url = "https://iss.moex.com/iss/securities.json"

    params = {
        "q": name,
        "iss.meta": "off"
    }

    response = requests.get(
        url,
        params=params,
        verify=False,
        timeout=15
    )
    response.raise_for_status()

    data = response.json()

    securities = data["securities"]["data"]
    columns = data["securities"]["columns"]

    result = []

    for security in securities:
        item = dict(zip(columns, security))

        if (
                item.get("type") in ("common_share", "preferred_share")
                and item.get("primary_boardid") == "TQBR"
                and item.get("is_traded") == 1
        ):
            result.append({
                "name": item.get("shortname"),
                "ticker": item.get("secid"),
                "type": item.get("type"),
                "market": item.get("primary_boardid")
            })

    return result


