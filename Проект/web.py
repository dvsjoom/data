
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from ai import analyze_report
from parser import extract_text
from analytics import calculate_bank_metrics, generate_bank_conclusion
from moex import get_share_price, calculate_market_cap


app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


SHARES = {
    "SBER": 21_586_948_000,
    "SBERP": 1_000_000_000
}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


def get_sber_market_cap():
    market_cap = 0

    for ticker, shares in SHARES.items():
        quote = get_share_price(ticker)

        if quote is None or quote.get("LAST") is None:
            raise ValueError(f"Не удалось получить котировку {ticker}")

        price = quote["LAST"]

        market_cap += calculate_market_cap(price, shares)

    return market_cap


@app.post("/upload")
async def upload_report(
        company: str = Form(...),
        report: UploadFile = File(...)
):
    if not report.filename.lower().endswith(".pdf"):
        return {"error": "Можно загружать только PDF-файлы"}

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    file_path = reports_dir / "uploaded_report.pdf"

    content = await report.read()

    if not content.startswith(b"%PDF"):
        return {"error": "Файл не является корректным PDF"}

    file_path.write_bytes(content)

    try:
        text = extract_text(str(file_path))
        data = analyze_report(text)

        if company.lower() == "сбербанк":
            market_cap = get_sber_market_cap()

            metrics = calculate_bank_metrics(
                profit=data["net_income"][0],
                equity=data["equity"][0],
                previous_equity=data["equity"][1],
                market_cap=market_cap / 1_000_000_000
            )

            conclusion = generate_bank_conclusion(metrics)

            return {
                "company": company,
                "filename": report.filename,
                "financial_data": data,
                "market_cap": round(market_cap / 1_000_000_000, 2),
                "metrics": metrics,
                "conclusion": conclusion
            }

        return {
            "company": company,
            "filename": report.filename,
            "financial_data": data,
            "message": "Для этой компании пока не настроен расчёт коэффициентов"
        }

    except Exception as error:
        return {"error": str(error)}
