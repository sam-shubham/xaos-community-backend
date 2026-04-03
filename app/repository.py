from __future__ import annotations

import sqlite3

from app import db


def create_user(connection: sqlite3.Connection, *, name: str, username: str, email: str, password_hash: str):
    user_id = db.new_id("user")
    created_at = db.now_iso()
    connection.execute(
        """
        INSERT INTO users (id, name, username, email, password_hash, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, name, username, email, password_hash, created_at),
    )
    return get_user_by_id(connection, user_id)


def get_user_by_id(connection: sqlite3.Connection, user_id: str):
    return connection.execute(
        "SELECT id, name, username, email, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def get_user_auth_by_email(connection: sqlite3.Connection, email: str):
    return connection.execute(
        """
        SELECT id, name, username, email, password_hash, created_at
        FROM users
        WHERE email = ?
        """,
        (email,),
    ).fetchone()


def username_exists(connection: sqlite3.Connection, username: str) -> bool:
    return (
        connection.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
        is not None
    )


def email_exists(connection: sqlite3.Connection, email: str) -> bool:
    return connection.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone() is not None


def create_post(
    connection: sqlite3.Connection,
    *,
    user_id: str,
    title: str,
    caption: str,
    tags: list[str],
    preview_image_url: str | None,
    fractal_state: dict | None,
    custom_formula: str | None,
    custom_init: str | None,
    parent_post_id: str | None,
):
    post_id = db.new_id("post")
    created_at = db.now_iso()
    is_legacy = 0 if fractal_state else 1
    connection.execute(
        """
        INSERT INTO posts (
            id, user_id, title, caption, content, tags_json, preview_image_url, image_url,
            fractal_state_json, custom_formula, custom_init, parent_post_id,
            likes_count, remixes_count, is_legacy, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?, ?)
        """,
        (
            post_id,
            user_id,
            title,
            caption,
            caption,
            db.dumps_json(tags),
            preview_image_url,
            preview_image_url,
            db.dumps_json(fractal_state),
            custom_formula,
            custom_init,
            parent_post_id,
            is_legacy,
            created_at,
            created_at,
        ),
    )
    if parent_post_id:
        connection.execute(
            """
            UPDATE posts
            SET remixes_count = remixes_count + 1, updated_at = ?
            WHERE id = ?
            """,
            (db.now_iso(), parent_post_id),
        )
    return get_post_by_id(connection, post_id)


def get_post_by_id(connection: sqlite3.Connection, post_id: str):
    return connection.execute(
        """
        SELECT
            p.*,
            u.id AS user_id_ref,
            u.name AS user_name,
            u.username AS user_username,
            u.email AS user_email,
            u.created_at AS user_created_at,
            parent.id AS parent_id,
            parent.title AS parent_title,
            parent.caption AS parent_caption,
            parent.preview_image_url AS parent_preview_image_url,
            parent.image_url AS parent_image_url,
            (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments_count
        FROM posts p
        JOIN users u ON u.id = p.user_id
        LEFT JOIN posts parent ON parent.id = p.parent_post_id
        WHERE p.id = ?
        """,
        (post_id,),
    ).fetchone()


def list_posts(connection: sqlite3.Connection):
    return connection.execute(
        """
        SELECT
            p.*,
            u.id AS user_id_ref,
            u.name AS user_name,
            u.username AS user_username,
            u.email AS user_email,
            u.created_at AS user_created_at,
            parent.id AS parent_id,
            parent.title AS parent_title,
            parent.caption AS parent_caption,
            parent.preview_image_url AS parent_preview_image_url,
            parent.image_url AS parent_image_url,
            (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments_count
        FROM posts p
        JOIN users u ON u.id = p.user_id
        LEFT JOIN posts parent ON parent.id = p.parent_post_id
        ORDER BY p.created_at DESC
        """
    ).fetchall()


def list_comments_for_post(connection: sqlite3.Connection, post_id: str):
    return connection.execute(
        """
        SELECT
            c.id,
            c.content,
            c.created_at,
            u.id AS user_id_ref,
            u.name AS user_name,
            u.username AS user_username,
            u.email AS user_email,
            u.created_at AS user_created_at
        FROM comments c
        JOIN users u ON u.id = c.user_id
        WHERE c.post_id = ?
        ORDER BY c.created_at ASC
        """,
        (post_id,),
    ).fetchall()


def create_comment(connection: sqlite3.Connection, *, post_id: str, user_id: str, content: str):
    comment_id = db.new_id("comment")
    connection.execute(
        """
        INSERT INTO comments (id, post_id, user_id, content, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (comment_id, post_id, user_id, content, db.now_iso()),
    )
    return connection.execute(
        """
        SELECT
            c.id,
            c.content,
            c.created_at,
            u.id AS user_id_ref,
            u.name AS user_name,
            u.username AS user_username,
            u.email AS user_email,
            u.created_at AS user_created_at
        FROM comments c
        JOIN users u ON u.id = c.user_id
        WHERE c.id = ?
        """,
        (comment_id,),
    ).fetchone()


def post_exists(connection: sqlite3.Connection, post_id: str) -> bool:
    return connection.execute("SELECT 1 FROM posts WHERE id = ?", (post_id,)).fetchone() is not None


def like_post(connection: sqlite3.Connection, *, post_id: str, user_id: str):
    existing = connection.execute(
        "SELECT 1 FROM likes WHERE post_id = ? AND user_id = ?",
        (post_id, user_id),
    ).fetchone()
    if existing is None:
        connection.execute(
            """
            INSERT INTO likes (id, post_id, user_id, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (db.new_id("like"), post_id, user_id, db.now_iso()),
        )
        connection.execute(
            "UPDATE posts SET likes_count = likes_count + 1, updated_at = ? WHERE id = ?",
            (db.now_iso(), post_id),
        )
    return get_post_by_id(connection, post_id)


def unlike_post(connection: sqlite3.Connection, *, post_id: str, user_id: str):
    deleted = connection.execute(
        "DELETE FROM likes WHERE post_id = ? AND user_id = ?",
        (post_id, user_id),
    ).rowcount
    if deleted:
        connection.execute(
            """
            UPDATE posts
            SET likes_count = CASE WHEN likes_count > 0 THEN likes_count - 1 ELSE 0 END,
                updated_at = ?
            WHERE id = ?
            """,
            (db.now_iso(), post_id),
        )
    return get_post_by_id(connection, post_id)
