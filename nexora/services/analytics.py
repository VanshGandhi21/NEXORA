from datetime import datetime, timezone, timedelta
from sqlalchemy import func, case
from ..database import SessionLocal
from ..models import Product, Customer, Order, ImportBatch, SalesRecord


def get_dashboard_metrics():

    session = SessionLocal()

    try:
        total_revenue = session.query(
            func.sum(Order.total_amount)
        ).filter(
            Order.status == "completed"
        ).scalar() or 0

        total_orders = session.query(
            func.count(Order.id)
        ).scalar()

        total_customers = session.query(
            func.count(Customer.id)
        ).scalar()

        total_products = session.query(
            func.count(Product.id)
        ).scalar()

        return {
            "total_revenue": round(total_revenue, 2),
            "total_orders": total_orders,
            "total_customers": total_customers,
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
        ).scalar()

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
            func.strftime(
                "%Y-%m", SalesRecord.sale_date
            ).label("month"),
            func.sum(
                SalesRecord.total_amount
            ).label("revenue"),
            func.sum(
                SalesRecord.quantity
            ).label("units_sold")
        ).filter(
            SalesRecord.sale_date.isnot(None)
        ).group_by(
            func.strftime("%Y-%m", SalesRecord.sale_date)
        ).order_by(
            func.strftime("%Y-%m", SalesRecord.sale_date)
        ).all()

        return [
            {
                "month": row.month,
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
            func.strftime("%Y-%m", Order.order_date).label("month"),
            func.sum(
                case(
                    (Order.status == "completed", Order.total_amount),
                    else_=0
                )
            ).label("revenue"),
            func.count(Order.id).label("orders")
        ).group_by(
            func.strftime("%Y-%m", Order.order_date)
        ).order_by(
            func.strftime("%Y-%m", Order.order_date)
        ).all()

        return [
            {
                "month": row.month,
                "revenue": round(row.revenue or 0, 2),
                "orders": row.orders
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

        current_month = now.strftime("%Y-%m")

        previous_month_date = now.replace(day=1) - timedelta(days=1)
        previous_month = previous_month_date.strftime("%Y-%m")
        current_day = now.strftime("%d")

        # Revenue: completed orders only
        current_revenue = session.query(
            func.sum(Order.total_amount)
        ).filter(
            Order.status == "completed",
            func.strftime("%Y-%m", Order.order_date) == current_month,
            func.strftime("%d", Order.order_date) <= current_day
        ).scalar() or 0

        previous_revenue = session.query(
            func.sum(Order.total_amount)
        ).filter(
            Order.status == "completed",
            func.strftime("%Y-%m", Order.order_date) == previous_month,
            func.strftime("%d", Order.order_date) <= current_day
        ).scalar() or 0

        # Orders: all orders, matching the dashboard KPI
        current_orders = session.query(
            func.count(Order.id)
        ).filter(
            func.strftime("%Y-%m", Order.order_date) == current_month,
            func.strftime("%d", Order.order_date) <= current_day
        ).scalar() or 0

        previous_orders = session.query(
            func.count(Order.id)
        ).filter(
            func.strftime("%Y-%m", Order.order_date) == previous_month,
            func.strftime("%d", Order.order_date) <= current_day
        ).scalar() or 0

        

        return {
            "revenue_growth": calculate_growth(
                current_revenue, previous_revenue
            ),
            "orders_growth": calculate_growth(
                current_orders, previous_orders
            )
        }

    finally:
        session.close()
