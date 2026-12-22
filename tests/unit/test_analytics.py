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

        def calculate_growth(current, previous):
            if previous == 0:
                return None

            return round(
                ((current - previous) / previous) * 100, 1
            )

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
