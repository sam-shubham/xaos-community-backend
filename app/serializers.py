from __future__ import annotations

from app import db


def serialize_user(row) -> dict:
    return {
        "id": row["id"] if "id" in row.keys() else row["user_id_ref"],
        "name": row["name"] if "name" in row.keys() else row["user_name"],
        "username": row["username"] if "username" in row.keys() else row["user_username"],
        "email": row["email"] if "email" in row.keys() else row["user_email"],
        "createdAt": row["created_at"] if "created_at" in row.keys() else row["user_created_at"],
    }


def serialize_comment(row) -> dict:
    return {
        "id": row["id"],
        "content": row["content"],
        "createdAt": row["created_at"],
        "user": {
            "id": row["user_id_ref"],
            "name": row["user_name"],
            "username": row["user_username"],
            "email": row["user_email"],
            "createdAt": row["user_created_at"],
        },
    }


def serialize_post(row, comments: list[dict] | None = None) -> dict:
    fractal_state = db.loads_json(row["fractal_state_json"])
    tags = db.loads_json(row["tags_json"]) or []
    return {
        "id": row["id"],
        "authorId": row["user_id"],
        "title": row["title"] or "Untitled Fractal",
        "caption": row["caption"] or row["content"],
        "tags": tags,
        "previewImageUrl": row["preview_image_url"] or row["image_url"],
        "fractalState": fractal_state,
        "customFormula": row["custom_formula"],
        "customInit": row["custom_init"],
        "parentPostId": row["parent_post_id"],
        "isRemix": bool(row["parent_post_id"]),
        "isLegacy": bool(row["is_legacy"]) or fractal_state is None,
        "stats": {
            "likesCount": row["likes_count"],
            "commentsCount": row["comments_count"],
            "remixesCount": row["remixes_count"],
        },
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
        "user": {
            "id": row["user_id_ref"],
            "name": row["user_name"],
            "username": row["user_username"],
            "email": row["user_email"],
            "createdAt": row["user_created_at"],
        },
        "parentPost": None
        if row["parent_id"] is None
        else {
            "id": row["parent_id"],
            "title": row["parent_title"],
            "caption": row["parent_caption"],
            "previewImageUrl": row["parent_preview_image_url"],
            "imageUrl": row["parent_image_url"],
        },
        "comments": comments or [],
    }
