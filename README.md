# FastAPI Backend

This folder contains the Python/FastAPI rewrite of the XaOS community backend.

## Local env

- Virtual environment: `fastapi_backend/.venv`
- Environment file: `fastapi_backend/.env`
- SQLite database: `fastapi_backend/fastapi_dev.db`

## Intended next steps

1. Install dependencies into the virtual environment.
2. Build the FastAPI app under `fastapi_backend/app/`.
3. Port auth, posts, comments, likes, remixes, and fractal-state payload handling.

## Commands

```bash
cd fastapi_backend
source .venv/bin/activate
python -m pip install -e .
python seed.py
uvicorn app.main:app --reload
```

## API surface

- Interactive docs are available at `/docs` and `/redoc`.
- `GET /health`
- `GET /auth/check-username`
- `POST /auth/signup`
- `POST /auth/login`
- `GET /auth/me`
- `GET /posts`
- `GET /posts/{post_id}`
- `POST /posts`
- `POST /posts/{post_id}/remix`
- `GET /posts/{post_id}/comments`
- `POST /posts/{post_id}/comments`
- `POST /posts/{post_id}/like`
- `DELETE /posts/{post_id}/like`
