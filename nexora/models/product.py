
from sqlalchemy import Integer, String, Float
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class Product(Base):

    # Database table name
    __tablename__ = "products"

    # Table columns
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    price: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    stock_quantity: Mapped[int] = mapped_column(
        Integer,
        default=0
    )
