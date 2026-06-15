import os
from flask import Flask
from dotenv import load_dotenv
from db import init_db
from auth import auth_bp
from api import api_bp

load_dotenv()


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ["FLASK_SECRET_KEY"]
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    with app.app_context():
        init_db()

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
