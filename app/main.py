from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query

from app import db, repository, serializers
from app.config import settings
from app.dependencies import require_user
from app.schemas import (
    AuthResponse,
    CommentCreateRequest,
    CommentResponse,
    LoginRequest,
    PostCreateRequest,
    PostResponse,
    SignupRequest,
    UserResponse,
    UsernameAvailabilityResponse,
)
from app.security import create_access_token, hash_password, verify_password


app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def startup_event() -> None:
    db.init_db()


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.get("/auth/check-username", response_model=UsernameAvailabilityResponse)
def check_username(username: str = Query(..., min_length=1)):
    normalized = username.strip().lower()
    with db.get_connection() as connection:
        return {"available": not repository.username_exists(connection, normalized)}


@app.post("/auth/signup", response_model=AuthResponse, status_code=201)
def signup(payload: SignupRequest):
    with db.get_connection() as connection:
        if repository.username_exists(connection, payload.username):
            raise HTTPException(status_code=409, detail="Username is already taken")
        if repository.email_exists(connection, str(payload.email)):
            raise HTTPException(status_code=409, detail="Email is already registered")

        user = repository.create_user(
            connection,
            name=payload.name.strip(),
            username=payload.username,
            email=str(payload.email),
            password_hash=hash_password(payload.password),
        )

    token = create_access_token(user["id"], user["email"], user["username"])
    return {"token": token, "user": serializers.serialize_user(user)}


@app.post("/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest):
    with db.get_connection() as connection:
        user = repository.get_user_auth_by_email(connection, str(payload.email))
        if user is None or not verify_password(payload.password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user["id"], user["email"], user["username"])
    return {"token": token, "user": serializers.serialize_user(user)}


@app.get("/auth/me", response_model=UserResponse)
def me(current_user: dict = Depends(require_user)):
    with db.get_connection() as connection:
        user = repository.get_user_by_id(connection, current_user["user_id"])
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return serializers.serialize_user(user)


@app.get("/posts", response_model=list[PostResponse])
def list_posts():
    with db.get_connection() as connection:
        rows = repository.list_posts(connection)
        result = []
        for row in rows:
            comments = [
                serializers.serialize_comment(comment)
                for comment in repository.list_comments_for_post(connection, row["id"])
            ]
            result.append(serializers.serialize_post(row, comments))
        return result


@app.get("/posts/{post_id}", response_model=PostResponse)
def get_post(post_id: str):
    with db.get_connection() as connection:
        row = repository.get_post_by_id(connection, post_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Post not found")
        comments = [
            serializers.serialize_comment(comment)
            for comment in repository.list_comments_for_post(connection, post_id)
        ]
        return serializers.serialize_post(row, comments)


@app.post("/posts", response_model=PostResponse, status_code=201)
def create_post(payload: PostCreateRequest, current_user: dict = Depends(require_user)):
    with db.get_connection() as connection:
        parent_post_id = payload.parentPostId
        fractal_state = payload.fractalState.model_dump() if payload.fractalState else None

        if parent_post_id:
            parent = repository.get_post_by_id(connection, parent_post_id)
            if parent is None:
                raise HTTPException(status_code=404, detail="Parent post not found")
            if fractal_state is None:
                fractal_state = db.loads_json(parent["fractal_state_json"])

        post = repository.create_post(
            connection,
            user_id=current_user["user_id"],
            title=payload.title or payload.caption or "Untitled Fractal",
            caption=payload.caption or payload.title or "",
            tags=payload.tags,
            preview_image_url=payload.previewImageUrl,
            fractal_state=fractal_state,
            custom_formula=payload.customFormula,
            custom_init=payload.customInit,
            parent_post_id=parent_post_id,
        )
        comments = [
            serializers.serialize_comment(comment)
            for comment in repository.list_comments_for_post(connection, post["id"])
        ]
        return serializers.serialize_post(post, comments)


@app.post("/posts/{post_id}/remix", response_model=PostResponse, status_code=201)
def remix_post(post_id: str, payload: PostCreateRequest, current_user: dict = Depends(require_user)):
    payload.parentPostId = post_id
    return create_post(payload, current_user)


@app.get("/posts/{post_id}/comments", response_model=list[CommentResponse])
def list_comments(post_id: str):
    with db.get_connection() as connection:
        if not repository.post_exists(connection, post_id):
            raise HTTPException(status_code=404, detail="Post not found")
        return [
            serializers.serialize_comment(comment)
            for comment in repository.list_comments_for_post(connection, post_id)
        ]


@app.post("/posts/{post_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment(post_id: str, payload: CommentCreateRequest, current_user: dict = Depends(require_user)):
    with db.get_connection() as connection:
        if not repository.post_exists(connection, post_id):
            raise HTTPException(status_code=404, detail="Post not found")
        comment = repository.create_comment(
            connection,
            post_id=post_id,
            user_id=current_user["user_id"],
            content=payload.content.strip(),
        )
        return serializers.serialize_comment(comment)


@app.post("/posts/{post_id}/like", response_model=PostResponse)
def like_post(post_id: str, current_user: dict = Depends(require_user)):
    with db.get_connection() as connection:
        if not repository.post_exists(connection, post_id):
            raise HTTPException(status_code=404, detail="Post not found")
        row = repository.like_post(connection, post_id=post_id, user_id=current_user["user_id"])
        comments = [
            serializers.serialize_comment(comment)
            for comment in repository.list_comments_for_post(connection, post_id)
        ]
        return serializers.serialize_post(row, comments)


@app.delete("/posts/{post_id}/like", response_model=PostResponse)
def unlike_post(post_id: str, current_user: dict = Depends(require_user)):
    with db.get_connection() as connection:
        if not repository.post_exists(connection, post_id):
            raise HTTPException(status_code=404, detail="Post not found")
        row = repository.unlike_post(connection, post_id=post_id, user_id=current_user["user_id"])
        comments = [
            serializers.serialize_comment(comment)
            for comment in repository.list_comments_for_post(connection, post_id)
        ]
        return serializers.serialize_post(row, comments)
