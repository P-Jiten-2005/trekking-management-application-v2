from flask import Flask, render_template

from admin import admin_bp
from auth import auth_bp
from init_db import init_db
from staff import staff_bp
from user import user_bp

app = Flask(__name__)
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(user_bp)
app.register_blueprint(staff_bp)
init_db()


@app.get("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run()
