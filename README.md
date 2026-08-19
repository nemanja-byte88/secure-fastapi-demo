# Secure FastAPI Demo

A minimal FastAPI service demonstrating core API security practices: 
JWT authentication, password hashing, input validation, and rate limiting.

## Features / security measures implemented

| Feature | How it's implemented |
|---|---|
| Password hashing | `bcrypt` — passwords are never stored in plain text |
| JWT authentication | Tokens signed with a secret key, expire after 30 minutes |
| Input validation | Pydantic models validate email format and password strength (min 8 chars, requires a digit and an uppercase letter) |
| Rate limiting | `slowapi` — max 5 requests/minute on `/register` and `/login` to reduce brute-force risk |
| Secrets management | `SECRET_KEY` loaded from `.env`, never hardcoded in source |
| CORS | Explicit allowed origins list, not a wildcard (`*`) |
| Protected routes | `/me` requires a valid Bearer token, returns 401 otherwise |

## Endpoints

- `GET /` — health check
- `GET /health` — health check
- `POST /register` — create a new user
- `POST /login` — authenticate and receive a JWT access token
- `GET /me` — protected route, requires `Authorization: Bearer <token>`

## Running it locally

```bash
pip install fastapi uvicorn "python-jose[cryptography]" bcrypt python-dotenv python-multipart slowapi "pydantic[email]"

# create a .env file with:
# SECRET_KEY=<a random secret, e.g. from `python -c "import secrets; print(secrets.token_hex(32))"`>
# ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=30

python -m uvicorn main:app --reload
```

Interactive API docs available at `http://127.0.0.1:8000/docs`.

## Security scan

Scanned with [Bandit](https://bandit.readthedocs.io/) — 0 findings (High, Medium, or Low) across all 3 source files.

```bash
python -m bandit -r . -x __pycache__
```

## Note on the in-memory "database"

User data is stored in a Python dictionary for demo simplicity, not a real 
database — it resets on server restart. In production this would be 
replaced with a proper database (PostgreSQL, etc.) with the same hashing 
and validation logic applied.

## About

Built as a learning exercise while transitioning into a SOC Analyst / 
cybersecurity role. Part of a broader portfolio including an 
[IOC Checker SaaS tool](https://ioc-checker.netlify.app), a Wazuh SIEM 
homelab, and a [Bandit SAST demo](https://github.com/nemanja-byte88/python-security-bandit-demo).
