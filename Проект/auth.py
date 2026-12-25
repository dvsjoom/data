from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

password_hasher = PasswordHasher()


@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


@router.post("/register")
async def register(
        request: Request,
        email: str = Form(...),
        password: str = Form(...),
        db: Session = Depends(get_db)
):
    email = email.strip().lower()

    if len(email) > 255 or "@" not in email:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Введите корректную почту"},
            status_code=400
        )

    if len(password) < 8:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Пароль должен содержать минимум 8 символов"},
            status_code=400
        )

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Пользователь с такой почтой уже существует"},
            status_code=400
        )

    user = User(
        email=email,
        password_hash=password_hasher.hash(password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()

        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Пользователь с такой почтой уже существует"},
            status_code=400
        )

    request.session["user_id"] = user.id

    return RedirectResponse(
        url="/",
        status_code=303
    )


@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@router.post("/login")
async def login(
        request: Request,
        email: str = Form(...),
        password: str = Form(...),
        db: Session = Depends(get_db)
):
    email = email.strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверная почта или пароль"},
            status_code=401
        )

    try:
        password_hasher.verify(user.password_hash, password)
    except (VerifyMismatchError, VerificationError):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверная почта или пароль"},
            status_code=401
        )

    if password_hasher.check_needs_rehash(user.password_hash):
        user.password_hash = password_hasher.hash(password)
        db.commit()

    request.session.clear()
    request.session["user_id"] = user.id

    return RedirectResponse(
        url="/",
        status_code=303
    )


@router.post("/logout")
async def logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )


def get_current_user(
        request: Request,
        db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if user_id is None:
        return None

    return db.query(User).filter(
        User.id == user_id
    ).first()
