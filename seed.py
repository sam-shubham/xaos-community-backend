from __future__ import annotations

from app import db, repository
from app.security import hash_password


MANDELBROT_STATE = {
    "formula": "mandel",
    "mode": "mandelbrot",
    "center": {"real": -0.745428, "imag": 0.113009},
    "view": {"rr": 0.00012, "ri": 0.00012},
    "maxIterations": 1200,
    "bailout": 4,
    "palette": {"type": "default", "seed": 0, "shift": 18, "manualShift": 0},
    "coloring": {"outColoring": 3, "inColoring": 0, "trueColorMode": 0, "interiorColor": 0},
    "angle": 0,
    "range": 3,
    "plane": 0,
    "juliaSeed": None,
    "perturbation": None,
}

REMIX_STATE = {
    **MANDELBROT_STATE,
    "center": {"real": -0.7454302, "imag": 0.1130121},
    "view": {"rr": 0.00001, "ri": 0.00001},
    "maxIterations": 1800,
    "palette": {"type": "default", "seed": 0, "shift": 42, "manualShift": 0},
    "coloring": {"outColoring": 5, "inColoring": 0, "trueColorMode": 0, "interiorColor": 0},
}

CUSTOM_STATE = {
    "formula": "user",
    "mode": "mandelbrot",
    "center": {"real": 0.0, "imag": 0.0},
    "view": {"rr": 2.5, "ri": 2.5},
    "maxIterations": 900,
    "bailout": 8,
    "palette": {"type": "default", "seed": 12, "shift": 7, "manualShift": 0},
    "coloring": {"outColoring": 2, "inColoring": 1, "trueColorMode": 0, "interiorColor": 0},
    "angle": 0,
    "range": 3,
    "plane": 0,
    "juliaSeed": None,
    "perturbation": None,
}


def main() -> None:
    db.init_db()
    with db.get_connection() as connection:
        connection.execute("DELETE FROM likes")
        connection.execute("DELETE FROM comments")
        connection.execute("DELETE FROM posts")
        connection.execute("DELETE FROM users")

        alice = repository.create_user(
            connection,
            name="Alice Johnson",
            username="alice",
            email="alice@example.com",
            password_hash=hash_password("alice123"),
        )
        bob = repository.create_user(
            connection,
            name="Bob Singh",
            username="bob",
            email="bob@example.com",
            password_hash=hash_password("bob12345"),
        )
        sam = repository.create_user(
            connection,
            name="Sam Carter",
            username="sam",
            email="sam@example.com",
            password_hash=hash_password("sam12345"),
        )

        primary = repository.create_post(
            connection,
            user_id=alice["id"],
            title="Blue Spiral Mandelbrot",
            caption="Found this near Seahorse Valley. Nice banding after palette shift.",
            tags=["mandelbrot", "deepzoom", "spiral", "blue"],
            preview_image_url="https://cdn.example.com/fractals/blue-spiral-mandelbrot.png",
            fractal_state=MANDELBROT_STATE,
            custom_formula=None,
            custom_init=None,
            parent_post_id=None,
        )
        repository.create_post(
            connection,
            user_id=sam["id"],
            title="Blue Spiral Mandelbrot Remix",
            caption="Zoomed deeper and changed palette shift.",
            tags=["remix", "mandelbrot", "deepzoom"],
            preview_image_url="https://cdn.example.com/fractals/blue-spiral-remix.png",
            fractal_state=REMIX_STATE,
            custom_formula=None,
            custom_init=None,
            parent_post_id=primary["id"],
        )
        repository.create_post(
            connection,
            user_id=bob["id"],
            title="Custom Flame Variant",
            caption="Testing a custom user formula.",
            tags=["custom-formula", "experimental"],
            preview_image_url="https://cdn.example.com/fractals/custom-flame.png",
            fractal_state=CUSTOM_STATE,
            custom_formula="z*z + c + sin(z)",
            custom_init="z",
            parent_post_id=None,
        )
        repository.create_post(
            connection,
            user_id=bob["id"],
            title="Old Fractal Upload",
            caption="Uploaded before fractalState support existed.",
            tags=["legacy"],
            preview_image_url="https://cdn.example.com/fractals/legacy.png",
            fractal_state=None,
            custom_formula=None,
            custom_init=None,
            parent_post_id=None,
        )

        repository.create_comment(
            connection,
            post_id=primary["id"],
            user_id=bob["id"],
            content="This seed data makes frontend testing much easier.",
        )
        repository.create_comment(
            connection,
            post_id=primary["id"],
            user_id=sam["id"],
            content="Remixes feel like the right primitive for fractal sharing.",
        )
        repository.like_post(connection, post_id=primary["id"], user_id=bob["id"])
        repository.like_post(connection, post_id=primary["id"], user_id=sam["id"])

    print("FastAPI seed complete.")
    print("alice@example.com / alice123")
    print("bob@example.com / bob12345")
    print("sam@example.com / sam12345")


if __name__ == "__main__":
    main()
