import json
from pathlib import Path
from uuid import uuid4

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Request,
    Depends,
    HTTPException
)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from ai import analyze_report
from analytics import (
    calculate_bank_metrics,
    generate_bank_conclusion,
    calculate_metrics,
    generate_company_conclusion,
    calculate_free_cash_flow,
    normalize_financial_data
)
from auth import router as auth_router, get_current_user
from companies import search_company
from database import get_db
from env import SECRET_KEY
from models import User, Report
from moex import (
    get_share_price,
    get_share_count,
    calculate_market_cap
)
from parser import extract_text

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="finscope_session",
    max_age=60 * 60 * 24 * 7,
    same_site="lax",
    https_only=False
)

app.include_router(auth_router)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(
        request: Request,
        current_user: User = Depends(get_current_user)
):
    if current_user is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "user": current_user
        }
    )


@app.get("/profile", response_class=HTMLResponse)
async def profile(
        request: Request,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    reports = (
        db.query(Report)
        .filter(Report.user_id == current_user.id)
        .order_by(Report.created_at.desc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "user": current_user,
            "reports": reports
        }
    )


@app.get("/reports/{report_id}", response_class=HTMLResponse)
async def view_report(
        report_id: int,
        request: Request,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user is None:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    report = (
        db.query(Report)
        .filter(
            Report.id == report_id,
            Report.user_id == current_user.id
        )
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Отчёт не найден"
        )

    return templates.TemplateResponse(
        request=request,
        name="report_detail.html",
        context={
            "user": current_user,
            "report": report
        }
    )


@app.post("/search-company")
async def find_company(
        company: str = Form(...),
        current_user: User = Depends(get_current_user)
):
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="Необходимо войти в аккаунт"
        )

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
        report: UploadFile = File(...),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="Необходимо войти в аккаунт"
        )

    if not report.filename or not report.filename.lower().endswith(".pdf"):
        return {
            "error": "Можно загружать только PDF-файлы"
        }

    file_path = None

    try:
        # Проверяем выбранную компанию и тикер.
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

        # Читаем PDF.
        content = await report.read()

        if not content.startswith(b"%PDF"):
            return {
                "error": "Файл не является корректным PDF"
            }

        # Создаём уникальное имя файла.
        reports_dir = Path(__file__).resolve().parent / "reports"
        reports_dir.mkdir(exist_ok=True)

        unique_filename = f"{uuid4().hex}.pdf"
        file_path = reports_dir / unique_filename

        file_path.write_bytes(content)

        # Извлекаем текст и анализируем отчёт.
        text = extract_text(str(file_path))

        data = analyze_report(text)

        print("\n========== ДАННЫЕ ДО НОРМАЛИЗАЦИИ ==========")
        print(json.dumps(data, ensure_ascii=False, indent=4))

        data = normalize_financial_data(data)

        company_type = data["company_type"]

        # Получаем рыночную капитализацию.
        market_cap, share_details = get_company_market_cap(
            ticker,
            selected_security["name"]
        )

        market_cap_billion = market_cap / 1_000_000_000

        # Рассчитываем показатели.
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
            raise ValueError(
                "Не удалось определить тип компании"
            )

        # Собираем полный результат анализа.
        result = {
            "company": selected_security["name"],
            "ticker": ticker,
            "filename": report.filename,
            "financial_data": data,
            "market_cap": round(market_cap_billion, 2),
            "shares": share_details,
            "metrics": metrics,
            "conclusion": conclusion
        }

        # Определяем год отчётности.
        periods = data.get("periods", [])
        report_year = None

        if periods:
            try:
                report_year = int(periods[0])
            except (ValueError, TypeError):
                report_year = None

        # Сохраняем отчёт в PostgreSQL.
        db_report = Report(
            user_id=current_user.id,
            company_name=selected_security["name"],
            ticker=ticker,
            filename=report.filename,
            file_path=str(file_path),
            report_year=report_year,
            analysis_result=result
        )

        db.add(db_report)
        db.commit()
        db.refresh(db_report)

        return result

    except Exception as error:
        db.rollback()

        # Если анализ или сохранение не удались,
        # удаляем временно сохранённый PDF.
        if file_path is not None and file_path.exists():
            file_path.unlink()

        return {
            "error": str(error)
        }

    finally:
        await report.close()
