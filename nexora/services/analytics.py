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