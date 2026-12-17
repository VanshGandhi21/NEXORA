from sqlalchemy import func
from ..database import SessionLocal
from ..models import Product, Customer, Order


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

def get_monthly_analytics():

    session = SessionLocal()

    try:
        results = session.query(
            func.strftime("%Y-%m", Order.order_date).label("month"),
            func.sum(Order.total_amount).label("revenue"),
            func.count(Order.id).label("orders")
        ).filter(
            Order.status == "completed"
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