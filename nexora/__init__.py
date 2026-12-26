
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

import os
import uuid
import tempfile

from .database import Base, engine
from . import models
from .etl.csv_processor import process_csv, load_sales_data


def create_app():
    load_dotenv()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
        static_url_path="/static"
    )

    project_root = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )

    # Configure upload storage
    if os.getenv("VERCEL") == "1":
        app.config["UPLOAD_FOLDER"] = os.path.join(
            tempfile.gettempdir(), "nexora_uploads"
        )
    else:
        app.config["UPLOAD_FOLDER"] = os.path.abspath(
            os.path.join(
                project_root,
                os.getenv("UPLOAD_FOLDER", "data/uploads")
            )
        )

    # Create local database directory only outside Vercel
    if os.getenv("VERCEL") != "1":
        os.makedirs("instance", exist_ok=True)

    # Create database tables
    Base.metadata.create_all(bind=engine)

    from .services.analytics import (
        get_dashboard_metrics,
        get_monthly_analytics,
        get_import_history,
        get_monthly_growth,
        get_imported_sales_metrics,
        get_monthly_imported_sales
    )

    secret_key = os.getenv("SECRET_KEY")
    app_env = os.getenv("APP_ENV", "development").lower()

    if not secret_key:
        if app_env == "production":
            raise RuntimeError("SECRET_KEY must be set in production.")

        secret_key = "nexora-development-key"

    app.config["SECRET_KEY"] = secret_key

    # Configure upload size
    max_upload_size = (
        4 * 1024 * 1024
        if os.getenv("VERCEL") == "1"
        else int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))
    )

    app.config["MAX_CONTENT_LENGTH"] = max_upload_size

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_file(error):
        max_size_mb = app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024)

        flash(
            f"File is too large. Maximum allowed size is {max_size_mb:g} MB.",
            "error"
        )

        return redirect(url_for("home"))

    @app.route("/")
    def home():
        metrics = get_dashboard_metrics()
        growth = get_monthly_growth()
        monthly_data = get_monthly_analytics()
        import_history = get_import_history()

        imported_sales = get_imported_sales_metrics()
        imported_monthly_data = get_monthly_imported_sales()

        return render_template(
            "index.html",
            metrics=metrics,
            growth=growth,
            monthly_data=monthly_data,
            import_history=import_history,
            imported_sales=imported_sales,
            imported_monthly_data=imported_monthly_data
        )

    @app.route("/upload", methods=["POST"])
    def upload_csv():

        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please select a CSV file.", "error")
            return redirect(url_for("home"))

        if not file.filename.lower().endswith(".csv"):
            flash("Only CSV files are allowed.", "error")
            return redirect(url_for("home"))

        file_path = None

        try:
            upload_folder = app.config["UPLOAD_FOLDER"]

            os.makedirs(upload_folder, exist_ok=True)

            filename = secure_filename(file.filename)

            if not filename:
                raise ValueError("Invalid filename.")

            stored_filename = f"{uuid.uuid4().hex}_{filename}"

            file_path = os.path.join(
                upload_folder, stored_filename
            )

            file.save(file_path)

            # Run ETL pipeline
            data = process_csv(file_path)

            records_inserted = load_sales_data(
                data,
                file_path,
                filename
            )

            flash(
                f"Successfully imported {records_inserted} sales records!",
                "success"
            )

        except ValueError as error:
            flash(str(error), "error")

        except Exception:
            app.logger.exception("CSV upload failed.")
            flash(
                "Upload failed due to an unexpected error.",
                "error"
            )

        finally:
            # Delete temporary CSV after processing
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    app.logger.exception(
                        "Could not delete temporary uploaded CSV."
                    )

        return redirect(url_for("home"))

    return app
