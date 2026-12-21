"""
IS 211 Final Project
Quality & Technology Insights

Flask Blogging Application
"""

import os
import secrets
import sqlite3

from functools import wraps
from contextlib import closing

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash

from database import get_db_connection, init_db
from seed import seed_database


# Application configuration
app = Flask(__name__)

app.config["SECRET_KEY"] = (
    os.environ.get("SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

csrf = CSRFProtect(app)


# Authentication decorator
def login_required(function):

    @wraps(function)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return decorated_function


# Public homepage
@app.route("/")
def index():

    with closing(get_db_connection()) as conn:

        posts = conn.execute(
            """
            SELECT
                posts.*,
                users.display_name AS author,
                categories.name AS category
            FROM posts
            JOIN users
                ON posts.user_id = users.user_id
            LEFT JOIN categories
                ON posts.category_id = categories.category_id
            WHERE posts.is_published = 1
            ORDER BY posts.published_date DESC,
                     posts.post_id DESC
            """
        ).fetchall()

    return render_template("index.html", posts=posts)


# Login route
@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with closing(get_db_connection()) as conn:

            user = conn.execute(
                """
                SELECT * FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["display_name"] = user["display_name"]

            flash("Login successful. Welcome back!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


# Logout route
@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("index"))


# Protected administrative dashboard
@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        posts = conn.execute(
            """
            SELECT posts.*, categories.name AS category
            FROM posts
            LEFT JOIN categories
                ON posts.category_id = categories.category_id
            WHERE posts.user_id = ?
            ORDER BY posts.created_at DESC,
                     posts.post_id DESC
            """,
            (user_id,)
        ).fetchall()

        categories = conn.execute(
             """
            SELECT
                categories.*,
                COUNT(posts.post_id) AS post_count
            FROM categories
            LEFT JOIN posts
                ON categories.category_id = posts.category_id
                AND categories.user_id = posts.user_id
            WHERE categories.user_id = ?
            GROUP BY
                categories.category_id,
                categories.user_id,
                categories.name
            ORDER BY categories.name
            """,
            (user_id,)
        ).fetchall()

    return render_template(
        "dashboard.html",
        posts=posts,
        categories=categories
    )

# Create a new blog post
@app.route("/posts/add", methods=["GET", "POST"])
@login_required
def add_post():

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        categories = conn.execute(
            """
            SELECT * FROM categories
            WHERE user_id = ?
            ORDER BY name
            """,
            (user_id,)
        ).fetchall()

        if request.method == "POST":

            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()

            category_value = request.form.get("category_id", "")
            category_id = None

            is_published = (
                1 if request.form.get("is_published") == "1"
                else 0
            )

            # Validate required fields
            if not title or not content:

                flash(
                    "Title and content are required.",
                    "danger"
                )

                return render_template(
                    "add_post.html",
                    categories=categories
                )

            # Validate category ownership
            if category_value:

                category = conn.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_id = ?
                    AND user_id = ?
                    """,
                    (category_value, user_id)
                ).fetchone()

                if category is None:

                    flash("Invalid category selected.", "danger")

                    return render_template(
                        "add_post.html",
                        categories=categories
                    )

                category_id = category["category_id"]

            # Insert the new post
            conn.execute(
                """
                INSERT INTO posts (
                    user_id,
                    category_id,
                    title,
                    content,
                    published_date,
                    is_published
                )
                VALUES (
                    ?, ?, ?, ?,
                    CASE
                        WHEN ? = 1 THEN CURRENT_TIMESTAMP
                        ELSE NULL
                    END,
                    ?
                )
                """,
                (
                    user_id,
                    category_id,
                    title,
                    content,
                    is_published,
                    is_published
                )
            )

            conn.commit()

            flash(
                "Blog post created successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

    return render_template(
        "add_post.html",
        categories=categories
    )

# Edit an existing blog post
@app.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        # Retrieve the post and verify ownership
        post = conn.execute(
            """
            SELECT * FROM posts
            WHERE post_id = ?
            AND user_id = ?
            """,
            (post_id, user_id)
        ).fetchone()

        if post is None:

            flash(
                "Post not found or access denied.",
                "danger"
            )

            return redirect(url_for("dashboard"))

        # Retrieve categories belonging to the user
        categories = conn.execute(
            """
            SELECT * FROM categories
            WHERE user_id = ?
            ORDER BY name
            """,
            (user_id,)
        ).fetchall()

        if request.method == "POST":

            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()

            category_value = request.form.get("category_id", "")
            category_id = None

            is_published = (
                1 if request.form.get("is_published") == "1"
                else 0
            )

            # Validate required fields
            if not title or not content:

                flash(
                    "Title and content are required.",
                    "danger"
                )

                return render_template(
                    "edit_post.html",
                    post=post,
                    categories=categories
                )

            # Validate category ownership
            if category_value:

                category = conn.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_id = ?
                    AND user_id = ?
                    """,
                    (category_value, user_id)
                ).fetchone()

                if category is None:

                    flash(
                        "Invalid category selected.",
                        "danger"
                    )

                    return render_template(
                        "edit_post.html",
                        post=post,
                        categories=categories
                    )

                category_id = category["category_id"]

            # Update the existing blog post
            conn.execute(
                """
                UPDATE posts
                SET title = ?,
                    content = ?,
                    category_id = ?,
                    published_date = CASE
                        WHEN ? = 0 THEN NULL
                        WHEN published_date IS NULL
                            THEN CURRENT_TIMESTAMP
                        ELSE published_date
                    END,
                    is_published = ?
                WHERE post_id = ?
                AND user_id = ?
                """,
                (
                    title,
                    content,
                    category_id,
                    is_published,
                    is_published,
                    post_id,
                    user_id
                )
            )

            conn.commit()

            flash(
                "Blog post updated successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

    return render_template(
        "edit_post.html",
        post=post,
        categories=categories
    )

# Delete an existing blog post
@app.route("/posts/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        result = conn.execute(
            """
            DELETE FROM posts
            WHERE post_id = ?
            AND user_id = ?
            """,
            (post_id, user_id)
        )

        conn.commit()

        if result.rowcount == 0:

            flash(
                "Post not found or access denied.",
                "danger"
            )

        else:

            flash(
                "Blog post deleted successfully!",
                "success"
            )

    return redirect(url_for("dashboard"))


# Create a new category
@app.route("/categories/add", methods=["GET", "POST"])
@login_required
def add_category():

    user_id = session["user_id"]

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        # Validate category name
        if not name:

            flash("Category name is required.", "danger")

            return render_template("add_category.html")

        if len(name) > 100:

            flash(
                "Category name cannot exceed 100 characters.",
                "danger"
            )

            return render_template("add_category.html")

        with closing(get_db_connection()) as conn:

            try:

                # Check for duplicate category names
                existing = conn.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE user_id = ?
                    AND name = ? COLLATE NOCASE
                    """,
                    (user_id, name)
                ).fetchone()

                if existing:

                    flash(
                        "A category with that name already exists.",
                        "warning"
                    )

                    return render_template("add_category.html")

                conn.execute(
                    """
                    INSERT INTO categories (user_id, name)
                    VALUES (?, ?)
                    """,
                    (user_id, name)
                )

                conn.commit()

            except sqlite3.IntegrityError:

                conn.rollback()

                flash(
                    "Unable to create category.",
                    "danger"
                )

                return render_template("add_category.html")

        flash("Category created successfully!", "success")

        return redirect(url_for("dashboard"))

    return render_template("add_category.html")


# Edit an existing category
@app.route(
    "/categories/<int:category_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_category(category_id):

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        # Retrieve category and verify ownership
        category = conn.execute(
            """
            SELECT * FROM categories
            WHERE category_id = ?
            AND user_id = ?
            """,
            (category_id, user_id)
        ).fetchone()

        if category is None:

            flash(
                "Category not found or access denied.",
                "danger"
            )

            return redirect(url_for("dashboard"))

        if request.method == "POST":

            name = request.form.get("name", "").strip()

            if not name or len(name) > 100:

                flash(
                    "Enter a category name between 1 and 100 characters.",
                    "danger"
                )

                return render_template(
                    "edit_category.html",
                    category=category
                )

            # Check for duplicate names
            existing = conn.execute(
                """
                SELECT category_id
                FROM categories
                WHERE user_id = ?
                AND name = ? COLLATE NOCASE
                AND category_id != ?
                """,
                (user_id, name, category_id)
            ).fetchone()

            if existing:

                flash(
                    "A category with that name already exists.",
                    "warning"
                )

                return render_template(
                    "edit_category.html",
                    category=category
                )

            try:

                conn.execute(
                    """
                    UPDATE categories
                    SET name = ?
                    WHERE category_id = ?
                    AND user_id = ?
                    """,
                    (name, category_id, user_id)
                )

                conn.commit()

            except sqlite3.IntegrityError:

                conn.rollback()

                flash("Unable to update category.", "danger")

                return render_template(
                    "edit_category.html",
                    category=category
                )

            flash(
                "Category updated successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

    return render_template(
        "edit_category.html",
        category=category
    )


# Delete an existing category
@app.route(
    "/categories/<int:category_id>/delete",
    methods=["POST"]
)
@login_required
def delete_category(category_id):

    user_id = session["user_id"]

    with closing(get_db_connection()) as conn:

        try:

            # Begin a database transaction
            conn.execute("BEGIN IMMEDIATE")

            # Verify category ownership
            category = conn.execute(
                """
                SELECT category_id
                FROM categories
                WHERE category_id = ?
                AND user_id = ?
                """,
                (category_id, user_id)
            ).fetchone()

            if category is None:

                conn.rollback()

                flash(
                    "Category not found or access denied.",
                    "danger"
                )

                return redirect(url_for("dashboard"))

            # Preserve articles by removing their category
            affected_posts = conn.execute(
                """
                UPDATE posts
                SET category_id = NULL
                WHERE category_id = ?
                AND user_id = ?
                """,
                (category_id, user_id)
            ).rowcount

            # Delete the category
            conn.execute(
                """
                DELETE FROM categories
                WHERE category_id = ?
                AND user_id = ?
                """,
                (category_id, user_id)
            )

            conn.commit()

            flash(
                f"Category deleted successfully! "
                f"{affected_posts} associated post(s) "
                f"reassigned to General.",
                "success"
            )

        except sqlite3.Error:

            conn.rollback()

            flash(
                "Unable to delete category. No changes were saved.",
                "danger"
            )

    return redirect(url_for("dashboard"))


# Application entry point
if __name__ == "__main__":

    init_db()

    # Local classroom demonstration accounts only
    seed_database()

    app.run(debug=True)
