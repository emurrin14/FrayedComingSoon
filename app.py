import os
import re
from flask import Flask, flash, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-frayed-coming-soon")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///subscribers.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Subscriber(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)


with app.app_context():
    db.create_all()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/subscribe", methods=["POST"])
def subscribe():
    email = (request.form.get("email") or "").strip().lower()

    if not email or not EMAIL_RE.match(email) or len(email) > 120:
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("index"))

    existing_sub = Subscriber.query.filter_by(email=email).first()
    if existing_sub:
        flash("You're already on the list.", "info")
        return redirect(url_for("index"))

    try:
        db.session.add(Subscriber(email=email))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("You're already on the list.", "info")
        return redirect(url_for("index"))

    flash("You're on the list. We'll be in touch.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
