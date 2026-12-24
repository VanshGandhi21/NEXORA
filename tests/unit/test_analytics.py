from nexora.services.analytics import calculate_growth
from datetime import datetime, timezone, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import nexora.services.analytics as analytics
from nexora.database import Base
from nexora.models import Customer, Order


def test_calculate_growth_positive():
    assert calculate_growth(120, 100) == 20.0


def test_calculate_growth_negative():
    assert calculate_growth(75, 100) == -25.0


def test_calculate_growth_no_previous_data():
    assert calculate_growth(100, 0) is None


def test_calculate_growth_no_change():
    assert calculate_growth(100, 100) == 0.0

def test_get_monthly_growth(tmp_path, monkeypatch):

    # Create a separate temporary database
    database_path = tmp_path / "test_analytics.db"

    test_engine = create_engine(
        f"sqlite:///{database_path}"
    )

    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False
    )

    monkeypatch.setattr(
        analytics, "SessionLocal", TestSessionLocal
    )

    session = TestSessionLocal()

    try:
        customer = Customer(
            name="Test Customer",
            email="test@example.com"
        )

        session.add(customer)
        session.commit()

        now = datetime.now(timezone.utc)

        previous_month = now.replace(day=1) - timedelta(days=1)

        previous_day = min(now.day, previous_month.day)

        current_date = now.replace(
            hour=12, minute=0, second=0, microsecond=0
        )

        previous_date = previous_month.replace(
            day=previous_day,
            hour=12, minute=0, second=0, microsecond=0
        )

        # Current month: 3 orders, 2 completed
        current_orders = [
            Order(customer_id=customer.id, total_amount=60,
                  status="completed", order_date=current_date),
            Order(customer_id=customer.id, total_amount=60,
                  status="completed", order_date=current_date),
            Order(customer_id=customer.id, total_amount=999,
                  status="pending", order_date=current_date)
        ]

        # Previous month: 4 orders, 2 completed
        previous_orders = [
            Order(customer_id=customer.id, total_amount=50,
                  status="completed", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=50,
                  status="completed", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=100,
                  status="pending", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=100,
                  status="pending", order_date=previous_date)
        ]

        session.add_all(current_orders + previous_orders)
        session.commit()

        result = analytics.get_monthly_growth()

        assert result["revenue_growth"] == 20.0
        assert result["orders_growth"] == -25.0

    finally:
        session.close()
        test_engine.dispose()

def test_get_monthly_analytics(tmp_path, monkeypatch):

    # Create a separate temporary database
    database_path = tmp_path / "test_monthly_analytics.db"

    test_engine = create_engine(
        f"sqlite:///{database_path}"
    )

    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False
    )

    monkeypatch.setattr(
        analytics, "SessionLocal", TestSessionLocal
    )

    session = TestSessionLocal()

    try:
        customer = Customer(
            name="Analytics Customer",
            email="analytics@example.com"
        )

        session.add(customer)
        session.commit()

        now = datetime.now(timezone.utc)

        current_date = now.replace(
            day=1, hour=12, minute=0, second=0, microsecond=0
        )

        previous_month = now.replace(day=1) - timedelta(days=1)

        previous_date = previous_month.replace(
            day=1, hour=12, minute=0, second=0, microsecond=0
        )

        orders = [
            # Current month
            Order(customer_id=customer.id, total_amount=60,
                  status="completed", order_date=current_date),
            Order(customer_id=customer.id, total_amount=60,
                  status="completed", order_date=current_date),
            Order(customer_id=customer.id, total_amount=999,
                  status="pending", order_date=current_date),

            # Previous month
            Order(customer_id=customer.id, total_amount=50,
                  status="completed", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=50,
                  status="completed", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=100,
                  status="pending", order_date=previous_date),
            Order(customer_id=customer.id, total_amount=100,
                  status="pending", order_date=previous_date)
        ]

        session.add_all(orders)
        session.commit()

        result = analytics.get_monthly_analytics()

        assert len(result) == 2

        assert result[0]["month"] == previous_month.strftime("%Y-%m")
        assert result[0]["revenue"] == 100
        assert result[0]["orders"] == 4

        assert result[1]["month"] == now.strftime("%Y-%m")
        assert result[1]["revenue"] == 120
        assert result[1]["orders"] == 3

    finally:
        session.close()
        test_engine.dispose()