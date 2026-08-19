from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from starlette.requests import Request

from models import UserRegister, UserLogin, Token
from security import hash_password, verify_password, create_access_token, decode_access_token

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="Secure API Demo")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS - u produkciji ovde ide TAČNA lista dozvoljenih domena, nikad "*"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # npr. tvoj frontend
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# In-memory "baza" - samo za demo, u pravoj aplikaciji ide prava baza (Postgres, itd.)
fake_users_db: dict[str, dict] = {}


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nevažeći ili istekao token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    email = payload.get("sub")
    user = fake_users_db.get(email)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Korisnik ne postoji")
    return user


@app.get("/")
def read_root():
    return {"message": "API radi!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def register(request: Request, user: UserRegister):
    if user.email in fake_users_db:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email već postoji")

    fake_users_db[user.email] = {
        "email": user.email,
        "hashed_password": hash_password(user.password),
    }
    return {"message": "Registracija uspešna"}


@app.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(request: Request, credentials: UserLogin):
    user = fake_users_db.get(credentials.email)
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pogrešan email ili password",
        )

    access_token = create_access_token(data={"sub": user["email"]})
    return Token(access_token=access_token)


@app.get("/me")
def read_me(current_user: dict = Depends(get_current_user)):
    return {"email": current_user["email"]}