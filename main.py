from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
import uvicorn

from database import engine, SessionLocal
from models import Base, User
from auth import hash_password, verify_password

app = FastAPI()

# Session Middleware
app.add_middleware(
    SessionMiddleware,
    secret_key="FastAPI_Internship_Project_2025"
)

Base.metadata.create_all(bind=engine)

templates = Jinja2Templates(directory="templates")


# Home Page
@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# Register Page
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )


# Register User
@app.post("/register")
def register_user(

    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)

):

    db = SessionLocal()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:

        db.close()

        return {
            "message": "Email already registered"
        }

    hashed_password = hash_password(password)

    new_user = User(
        username=username,
        email=email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()

    db.close()

    return RedirectResponse(
        url="/login",
        status_code=302
    )


# Login Page
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# Login User
@app.post("/login")
def login_user(

    request: Request,
    email: str = Form(...),
    password: str = Form(...)

):

    db = SessionLocal()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user and verify_password(password, user.password):

        request.session["user_id"] = user.id

        db.close()

        return RedirectResponse(
            url="/profile",
            status_code=302
        )

    db.close()

    return {
        "message": "Invalid email or password"
    }


# Profile Page
@app.get("/profile", response_class=HTMLResponse)
def profile(request: Request):

    user_id = request.session.get("user_id")

    if not user_id:

        return RedirectResponse(
            url="/login",
            status_code=302
        )

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    db.close()

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "username": user.username,
            "email": user.email
        }
    )


# Update Profile
@app.post("/update-profile")
def update_profile(

    request: Request,
    username: str = Form(...),
    email: str = Form(...)

):

    user_id = request.session.get("user_id")

    if not user_id:

        return RedirectResponse(
            url="/login",
            status_code=302
        )

    db = SessionLocal()

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    existing_email = db.query(User).filter(
        User.email == email,
        User.id != user_id
    ).first()

    if existing_email:

        db.close()

        return {
            "message": "Email already exists"
        }

    user.username = username
    user.email = email

    db.commit()

    db.close()

    return RedirectResponse(
        url="/profile",
        status_code=302
    )


# Logout
@app.get("/logout")
def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=302
    )


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )