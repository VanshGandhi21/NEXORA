
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, DateTime

from ..database import Base


class SalesRecord(Base):

    __tablename__ = "sales_records"

    id = Column(Integer, primary_key=True, index=True)

    product_name = Column(String(100), nullable=False)

    quantity = Column(Integer, nullable=False)

    price = Column(Float, nullable=False)

    total_amount = Column(Float, nullable=False)

    sale_date = Column(DateTime, nullable=True)

    imported_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
