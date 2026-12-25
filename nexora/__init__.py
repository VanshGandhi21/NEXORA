# from sqlalchemy import func
# from .database import SessionLocal
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
import os
from .database import Base, engine
from . import models
import os
from werkzeug.utils import secure_filename

from .etl.csv_processor import process_csv, load_sales_data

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

    from .services.analytics import (
        get_dashboard_metrics,
        get_monthly_analytics,
        get_import_history,
        get_monthly_growth,
        get_imported_sales_metrics,
        get_monthly_imported_sales
    )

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

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "nexora-development-key"
    )



    @app.route("/upload", methods=["POST"])
    def upload_csv():

        file = request.files.get("file")

        # Check whether a file was selected
        if not file or file.filename == "":
            flash("Please select a CSV file.", "error")
            return redirect(url_for("home"))

        # Check file extension
        if not file.filename.lower().endswith(".csv"):
            flash("Only CSV files are allowed.", "error")
            return redirect(url_for("home"))

        try:
            # Create upload folder
            project_root = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..")
            )

            upload_folder = os.path.join(
                project_root, "data", "uploads"
            )

            os.makedirs(upload_folder, exist_ok=True)

            # Save uploaded file safely
            filename = secure_filename(file.filename)
            file_path = os.path.join(upload_folder, filename)

            file.save(file_path)

            # Run ETL pipeline
            data = process_csv(file_path)

            # Save processed records into SQLite
            records_inserted = load_sales_data(data, file_path, filename)

            flash(
                f"Successfully imported {records_inserted} sales records!",
                 "success"
            )

        except ValueError as error:
            flash(str(error), "error")

        except Exception as error:
            flash(f"Upload failed: {error}", "error")
        return redirect(url_for("home"))
    
    return app