
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime

from ..database import Base


class ImportBatch(Base):

    __tablename__ = "import_batches"

    id = Column(Integer, primary_key=True)

    file_hash = Column(String(64), unique=True, nullable=False)

    filename = Column(String(255), nullable=False)

    records_imported = Column(Integer, nullable=False)

    imported_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
