from sqlalchemy import func
from .database import SessionLocal
from flask import Flask, render_template
from dotenv import load_dotenv
import os
from .database import Base, engine
from . import models
def create_app():
    load_dotenv()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
        static_url_path="/static"
)
        # Create database directory if it doesn't exist
    os.makedirs("instance", exist_ok=True)

    # Create all database tables
    Base.metadata.create_all(bind=engine)

    from .services.analytics import get_dashboard_metrics

    @app.route("/")
    def home():
        metrics = get_dashboard_metrics()
        return render_template("index.html", metrics=metrics)

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "nexora-development-key"
    )

    return app
