import os
import re
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient

load_dotenv()

app = Flask(__name__)
collection = MongoClient(os.environ["MONGODB_URI"])[os.environ.get("DB_NAME", "form_app")][os.environ.get("COLLECTION_NAME", "submissions")]
EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")


@app.route("/")
def form():
    return render_template("index.html", error=None, name="", email="", message="")


@app.route("/todopage")
def todopage():
    return render_template("todopage.html")


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()
    error = None

    if not name or not email or not message:
        return render_template("index.html", error="All fields are required.", name=name, email=email, message=message)

    elif not EMAIL_RE.match(email):
        return render_template("index.html", error="Invalid email address.", name=name, email=email, message=message)
    else:
        try:
            collection.insert_one({
                "name": name,
                "email": email,
                "message": message,
                "timestamp": datetime.now(timezone.utc)
            })
            return redirect(url_for("success"))
        except Exception:
            error = "could not save your data. please try again."

            return render_template("index.html", error=error, name=name, email=email, message=message)


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    item_name = request.form.get("itemName", "").strip()
    item_description = request.form.get("itemDescription", "").strip()

    if not item_name or not item_description:
        return jsonify({
            "success": False,
            "message": "Item name and item description are required."
        }), 400

    try:
        collection.insert_one({
            "itemName": item_name,
            "itemDescription": item_description,
            "createdAt": datetime.now(timezone.utc)
        })
        return jsonify({
            "success": True,
            "message": "To-do item saved successfully."
        }), 201
    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to save the to-do item."
        }), 500


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 3000)), debug=True)