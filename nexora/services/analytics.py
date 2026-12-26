
from datetime import datetime, timezone, timedelta

from sqlalchemy import func, extract

from ..database import SessionLocal
from ..models import ImportBatch, SalesRecord


def get_dashboard_metrics():

    session = SessionLocal()

    try:
        total_revenue = session.query(
            func.sum(SalesRecord.total_amount)
        ).scalar() or 0

        total_records = session.query(
            func.count(SalesRecord.id)
        ).scalar() or 0

        total_units = session.query(
            func.sum(SalesRecord.quantity)
        ).scalar() or 0

        total_products = session.query(
            func.count(
                func.distinct(SalesRecord.product_name)
            )
        ).scalar() or 0

        return {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_records,
            "total_customers": total_units,
            "total_products": total_products
        }

    finally:
        session.close()


def get_imported_sales_metrics():

    session = SessionLocal()

    try:
        total_revenue = session.query(
            func.sum(SalesRecord.total_amount)
        ).scalar() or 0

        total_units = session.query(
            func.sum(SalesRecord.quantity)
        ).scalar() or 0

        total_records = session.query(
            func.count(SalesRecord.id)
        ).scalar() or 0

        return {
            "total_revenue": round(total_revenue, 2),
            "total_units": total_units,
            "total_records": total_records
        }

    finally:
        session.close()


def get_monthly_imported_sales():

    session = SessionLocal()

    try:
        results = session.query(
            extract("year", SalesRecord.sale_date).label("year"),
            extract("month", SalesRecord.sale_date).label("month"),
            func.sum(SalesRecord.total_amount).label("revenue"),
            func.sum(SalesRecord.quantity).label("units_sold")
        ).filter(
            SalesRecord.sale_date.isnot(None)
        ).group_by(
            extract("year", SalesRecord.sale_date),
            extract("month", SalesRecord.sale_date)
        ).order_by(
            extract("year", SalesRecord.sale_date),
            extract("month", SalesRecord.sale_date)
        ).all()

        return [
            {
                "month": f"{int(row.year):04d}-{int(row.month):02d}",
                "revenue": round(row.revenue or 0, 2),
                "units_sold": row.units_sold or 0
            }
            for row in results
        ]

    finally:
        session.close()


def get_monthly_analytics():

    session = SessionLocal()

    try:
        results = session.query(
            extract("year", SalesRecord.sale_date).label("year"),
            extract("month", SalesRecord.sale_date).label("month"),
            func.sum(SalesRecord.total_amount).label("revenue"),
            func.sum(SalesRecord.quantity).label("orders")
        ).filter(
            SalesRecord.sale_date.isnot(None)
        ).group_by(
            extract("year", SalesRecord.sale_date),
            extract("month", SalesRecord.sale_date)
        ).order_by(
            extract("year", SalesRecord.sale_date),
            extract("month", SalesRecord.sale_date)
        ).all()

        return [
            {
                "month": f"{int(row.year):04d}-{int(row.month):02d}",
                "revenue": round(row.revenue or 0, 2),
                "orders": row.orders or 0
            }
            for row in results
        ]

    finally:
        session.close()


def get_import_history():

    session = SessionLocal()

    try:
        imports = session.query(ImportBatch).order_by(
            ImportBatch.imported_at.desc()
        ).all()

        return [
            {
                "filename": item.filename,
                "records_imported": item.records_imported,
                "imported_at": item.imported_at.strftime(
                    "%d %b %Y, %I:%M %p"
                )
            }
            for item in imports
        ]

    finally:
        session.close()


def calculate_growth(current, previous):

    if previous == 0:
        return None

    return round(
        ((current - previous) / previous) * 100, 1
    )


def get_monthly_growth():

    session = SessionLocal()

    try:
        now = datetime.now(timezone.utc)

        current_month_start = now.replace(
            day=1,
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        current_period_end = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        ) + timedelta(days=1)

        previous_month_last_day = (
            current_month_start - timedelta(days=1)
        )

        previous_month_start = previous_month_last_day.replace(
            day=1
        )

        days_to_compare = min(
            now.day,
            previous_month_last_day.day
        )

        previous_period_end = previous_month_start + timedelta(
            days=days_to_compare
        )

        current_revenue = session.query(
            func.sum(SalesRecord.total_amount)
        ).filter(
            SalesRecord.sale_date >= current_month_start,
            SalesRecord.sale_date < current_period_end
        ).scalar() or 0

        previous_revenue = session.query(
            func.sum(SalesRecord.total_amount)
        ).filter(
            SalesRecord.sale_date >= previous_month_start,
            SalesRecord.sale_date < previous_period_end
        ).scalar() or 0

        current_records = session.query(
            func.count(SalesRecord.id)
        ).filter(
            SalesRecord.sale_date >= current_month_start,
            SalesRecord.sale_date < current_period_end
        ).scalar() or 0

        previous_records = session.query(
            func.count(SalesRecord.id)
        ).filter(
            SalesRecord.sale_date >= previous_month_start,
            SalesRecord.sale_date < previous_period_end
        ).scalar() or 0

        return {
            "revenue_growth": calculate_growth(
                current_revenue, previous_revenue
            ),
            "orders_growth": calculate_growth(
                current_records, previous_records
            )
        }

    finally:
        session.close()
