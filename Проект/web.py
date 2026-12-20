
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ai import analyze_report
from analytics import (
    calculate_bank_metrics,
    generate_bank_conclusion,
    calculate_metrics,
    generate_company_conclusion,
    calculate_free_cash_flow,
    normalize_financial_data
)
from companies import search_company
from moex import (
    get_share_price,
    get_share_count,
    calculate_market_cap
)
from parser import extract_text


app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.post("/search-company")
async def find_company(company: str = Form(...)):
    try:
        securities = search_company(company)

        if not securities:
            return {
                "error": "Компании по вашему запросу не найдены"
            }

        return {
            "companies": securities
        }

    except Exception as error:
        return {"error": str(error)}


def get_company_market_cap(ticker, company_name):
    shares = get_share_count(ticker)

    if shares is None:
        raise ValueError(
            f"Не удалось получить количество акций {ticker}"
        )

    quote = get_share_price(ticker)

    if quote is None or quote.get("LAST") is None:
        raise ValueError(
            f"Не удалось получить котировку {ticker}"
        )

    price = quote["LAST"]

    if price <= 0:
        raise ValueError(
            f"Некорректная цена акции {ticker}"
        )

    market_cap = calculate_market_cap(price, shares)

    share_details = [{
        "ticker": ticker,
        "name": company_name,
        "shares": shares,
        "price": price,
        "market_cap": round(market_cap, 2)
    }]

    return market_cap, share_details


@app.post("/upload")
async def upload_report(
    company: str = Form(...),
    ticker: str = Form(...),
    report: UploadFile = File(...)
):
    if not report.filename.lower().endswith(".pdf"):
        return {"error": "Можно загружать только PDF-файлы"}

    try:
        # Проверяем, что выбранный тикер действительно
        # присутствует среди результатов поиска компании.
        securities = search_company(company)

        selected_security = next(
            (
                security for security in securities
                if security["ticker"] == ticker
            ),
            None
        )

        if selected_security is None:
            return {
                "error": "Выбранная акция не соответствует компании"
            }

        reports_dir = Path("reports")
        reports_dir.mkdir(exist_ok=True)

        file_path = reports_dir / "uploaded_report.pdf"

        content = await report.read()

        if not content.startswith(b"%PDF"):
            return {"error": "Файл не является корректным PDF"}

        file_path.write_bytes(content)

        text = extract_text(str(file_path))

        data = analyze_report(text)

        # Приводим финансовые показатели к миллиардам рублей.
        data = normalize_financial_data(data)

        company_type = data["company_type"]

        market_cap, share_details = get_company_market_cap(
            ticker,
            selected_security["name"]
        )

        market_cap_billion = market_cap / 1_000_000_000

        if company_type == "bank":
            metrics = calculate_bank_metrics(
                profit=data["net_income"][0],
                equity=data["equity"][0],
                previous_equity=data["equity"][1],
                market_cap=market_cap_billion
            )

            conclusion = generate_bank_conclusion(metrics)

        elif company_type == "ordinary":
            fcf = data["free_cash_flow"][0]

            if fcf is None:
                fcf = calculate_free_cash_flow(
                    data["operating_cash_flow"][0],
                    data["capital_expenditures"][0]
                )

            metrics = calculate_metrics(
                revenue=data["revenue"][0],
                net_income=data["net_income"][0],
                fcf=fcf,
                market_cap=market_cap_billion
            )

            conclusion = generate_company_conclusion(metrics)

        else:
            raise ValueError("Не удалось определить тип компании")

        return {
            "company": selected_security["name"],
            "ticker": ticker,
            "filename": report.filename,
            "financial_data": data,
            "market_cap": round(market_cap_billion, 2),
            "shares": share_details,
            "metrics": metrics,
            "conclusion": conclusion
        }

    except Exception as error:
        return {"error": str(error)}
