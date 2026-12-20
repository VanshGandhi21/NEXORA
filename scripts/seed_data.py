from datetime import datetime, timedelta, timezone

from nexora.database import SessionLocal
from nexora.models import Product, Customer, Order, OrderItem


def seed_products(session):

    products = [
        {"name": "Laptop", "category": "Electronics", "price": 55000, "stock_quantity": 12},
        {"name": "Keyboard", "category": "Accessories", "price": 1500, "stock_quantity": 35},
        {"name": "Mouse", "category": "Accessories", "price": 700, "stock_quantity": 50},
        {"name": "Monitor", "category": "Electronics", "price": 12000, "stock_quantity": 18},
        {"name": "Headphones", "category": "Audio", "price": 2500, "stock_quantity": 25},
        {"name": "Smartphone", "category": "Electronics", "price": 30000, "stock_quantity": 20},
        {"name": "Webcam", "category": "Accessories", "price": 3500, "stock_quantity": 15},
        {"name": "USB Drive", "category": "Storage", "price": 600, "stock_quantity": 60},
        {"name": "External SSD", "category": "Storage", "price": 6500, "stock_quantity": 22},
        {"name": "Tablet", "category": "Electronics", "price": 22000, "stock_quantity": 10},
        {"name": "Printer", "category": "Electronics", "price": 9000, "stock_quantity": 8},
        {"name": "Speakers", "category": "Audio", "price": 3200, "stock_quantity": 17},
        {"name": "Microphone", "category": "Audio", "price": 2800, "stock_quantity": 14},
        {"name": "Power Bank", "category": "Accessories", "price": 1800, "stock_quantity": 30},
        {"name": "Router", "category": "Networking", "price": 2400, "stock_quantity": 19},
        {"name": "Graphics Tablet", "category": "Accessories", "price": 7500, "stock_quantity": 9},
        {"name": "Smartwatch", "category": "Wearables", "price": 5000, "stock_quantity": 16},
        {"name": "Camera", "category": "Electronics", "price": 42000, "stock_quantity": 6},
        {"name": "Laptop Stand", "category": "Accessories", "price": 1100, "stock_quantity": 28},
        {"name": "Gaming Controller", "category": "Gaming", "price": 3800, "stock_quantity": 13}
    ]

    existing_names = {
        name for (name,) in session.query(Product.name).all()
    }

    for product_data in products:
        if product_data["name"] not in existing_names:
            session.add(Product(**product_data))

    session.commit()

    print("Products added successfully!")


def seed_customers(session):

    customers = [
        {"name": "Rahul Sharma", "email": "rahul@example.com", "phone": "9876543210"},
        {"name": "Priya Patel", "email": "priya@example.com", "phone": "9876543211"},
        {"name": "Aarav Mehta", "email": "aarav@example.com", "phone": "9876543212"},
        {"name": "Ananya Shah", "email": "ananya@example.com", "phone": "9876543213"},
        {"name": "Rohan Verma", "email": "rohan@example.com", "phone": "9876543214"},
        {"name": "Neha Joshi", "email": "neha@example.com", "phone": "9876543215"},
        {"name": "Karan Desai", "email": "karan@example.com", "phone": "9876543216"},
        {"name": "Isha Gupta", "email": "isha@example.com", "phone": "9876543217"},
        {"name": "Aditya Shah", "email": "aditya@example.com", "phone": "9876543218"},
        {"name": "Sneha Mehta", "email": "sneha@example.com", "phone": "9876543219"},
        {"name": "Dev Patel", "email": "dev@example.com", "phone": "9876543220"},
        {"name": "Mira Joshi", "email": "mira@example.com", "phone": "9876543221"},
        {"name": "Arjun Rao", "email": "arjun@example.com", "phone": "9876543222"},
        {"name": "Kavya Shah", "email": "kavya@example.com", "phone": "9876543223"},
        {"name": "Vivaan Mehta", "email": "vivaan@example.com", "phone": "9876543224"}
    ]

    existing_emails = {
        email for (email,) in session.query(Customer.email).all()
    }

    for customer_data in customers:
        if customer_data["email"] not in existing_emails:
            session.add(Customer(**customer_data))

    session.commit()

    print("Customers added successfully!")


def seed_orders(session):

    customers = session.query(Customer).all()
    products = session.query(Product).all()

    if not customers or not products:
        print("Please seed customers and products first!")
        return

    # Avoid duplicate sample orders
    if session.query(Order).first():
        print("Orders already exist. Skipping.")
        return

    for i in range(20):

        customer = customers[i % len(customers)]

        order = Order(
            customer_id=customer.id,
            status="completed",
            order_date=datetime.now(timezone.utc)- timedelta(days=i * 5),
            total_amount=0
        )

        session.add(order)
        session.flush()

        selected_products = [
            products[i % len(products)],
            products[(i + 1) % len(products)]
        ]

        total = 0

        for product in selected_products:

            quantity = (i % 3) + 1

            item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=product.price
            )

            session.add(item)

            total += quantity * product.price

        order.total_amount = total

    session.commit()

    print("Sample orders added successfully!")


def main():

    # Open database session
    session = SessionLocal()

    try:
        # Insert products first
        seed_products(session)

        # Insert customers next
        seed_customers(session)

        # Create orders and order items
        seed_orders(session)

        print("NEXORA sample data setup completed!")

    except Exception as error:
        session.rollback()
        print(f"An error occurred: {error}")

    finally:
        session.close()


if __name__ == "__main__":
    main()
