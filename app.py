
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
import sqlite3
import os
import uuid

app = Flask(__name__)

# Application settings
app.config["UPLOAD_FOLDER"] = os.path.abspath("uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.secret_key = os.environ.get("SECRET_KEY", "lost_found_secret_key")

# Create uploads folder if it does not exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

DATABASE = "lost_found.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            color TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT,
            contact TEXT NOT NULL,
            image TEXT
        )
    """)

    conn.commit()
    conn.close()


# Display uploaded images
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Report lost or found item
@app.route("/report/<item_type>", methods=["GET", "POST"])
def report(item_type):

    if item_type not in ["lost", "found"]:
        return "Invalid item type", 404

    if request.method == "POST":

        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        color = request.form.get("color", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        contact = request.form.get("contact", "").strip()

        if not all([item_name, category, color, location, contact]):
            return "Please fill all required fields", 400

        # Handle gallery or camera photo
        image_files = request.files.getlist("image")
        image_name = None

        for image in image_files:

            if image and image.filename:

                filename = secure_filename(image.filename)

                if not filename:
                    return "Invalid image filename", 400

                extension = os.path.splitext(filename)[1].lower()

                allowed_extensions = [
                    ".jpg", ".jpeg", ".png", ".webp"
                ]

                if extension not in allowed_extensions:
                    return "Only JPG, JPEG, PNG and WEBP images are allowed", 400

                # Generate unique filename
                image_name = uuid.uuid4().hex + extension

                # Save image
                image.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        image_name
                    )
                )

                break

        conn = get_db()

        conn.execute("""
            INSERT INTO items
            (item_type, item_name, category, color,
             location, description, contact, image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item_type, item_name, category, color,
            location, description, contact, image_name
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("matches"))

    return render_template(
        "lost.html" if item_type == "lost" else "found.html"
    )


# Smart matching system
@app.route("/matches")
def matches():

    conn = get_db()

    lost_items = conn.execute(
        "SELECT * FROM items WHERE item_type='lost'"
    ).fetchall()

    found_items = conn.execute(
        "SELECT * FROM items WHERE item_type='found'"
    ).fetchall()

    conn.close()

    matched_items = []

    for lost in lost_items:
        for found in found_items:

            score = 0

            if lost["category"].lower() == found["category"].lower():
                score += 40

            if lost["color"].lower() == found["color"].lower():
                score += 25

            if lost["item_name"].lower() == found["item_name"].lower():
                score += 20

            if lost["location"].lower() == found["location"].lower():
                score += 15

            if score >= 40:
                matched_items.append({
                    "lost": lost,
                    "found": found,
                    "score": score
                })

    matched_items.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return render_template(
        "matches.html",
        matched_items=matched_items
    )


# Initialize database when application starts
init_db()


# Run locally
if __name__ == "__main__":
    app.run(debug=True)
