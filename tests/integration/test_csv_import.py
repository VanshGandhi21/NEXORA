import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from nexora.database import Base
from nexora.models import SalesRecord, ImportBatch
import nexora.etl.csv_processor as csv_processor

@pytest.fixture
def test_db(tmp_path, monkeypatch):

    db_path = tmp_path / "test_nexora.db"

    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False
    )

    Base.metadata.create_all(bind=engine)

    monkeypatch.setattr(
        csv_processor,
        "SessionLocal",
        TestingSessionLocal
    )

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()

def test_csv_import_pipeline(test_db, tmp_path):

    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "product_name,quantity,price,sale_date\n"
        "Laptop,2,50000,2026-10-15\n"
        "Mouse,3,500,2026-10-18",
        encoding="utf-8"
    )

    # Run the complete ETL pipeline
    data = csv_processor.process_csv(csv_file)

    records_inserted = csv_processor.load_sales_data(
        data,
        csv_file,
        "sales.csv"
    )

    # Verify database records
    session = test_db()

    try:
        records = session.query(SalesRecord).all()
        batches = session.query(ImportBatch).all()

        assert records_inserted == 2
        assert len(records) == 2
        assert len(batches) == 1

        assert records[0].product_name == "Laptop"
        assert records[0].total_amount == 100000

    finally:
        session.close()

def test_duplicate_csv_import_rejected(test_db, tmp_path):

    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "product_name,quantity,price,sale_date\n"
        "Laptop,2,50000,2026-10-15\n"
        "Mouse,3,500,2026-10-18",
        encoding="utf-8"
    )

    data = csv_processor.process_csv(csv_file)

    # First import should succeed
    csv_processor.load_sales_data(
        data, csv_file, "sales.csv"
    )

    # Second import should be rejected
    with pytest.raises(
        ValueError,
        match="This CSV file has already been imported"
    ):
        csv_processor.load_sales_data(
            data, csv_file, "sales.csv"
        )

    session = test_db()

    try:
        records = session.query(SalesRecord).all()
        batches = session.query(ImportBatch).all()

        assert len(records) == 2
        assert len(batches) == 1

    finally:
        session.close()

def test_failed_import_rolls_back(test_db, tmp_path, monkeypatch):

    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "product_name,quantity,price,sale_date\n"
        "Laptop,2,50000,2026-10-15\n",
        encoding="utf-8"
    )

    data = csv_processor.process_csv(csv_file)

    def failing_session():
        session = test_db()

        def fail_after_flush(session, flush_context):
            raise RuntimeError("Simulated database failure")

        event.listen(session, "after_flush", fail_after_flush)

        return session

    monkeypatch.setattr(
        csv_processor,
        "SessionLocal",
        failing_session
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated database failure"
    ):
        csv_processor.load_sales_data(
            data, csv_file, "sales.csv"
        )

    session = test_db()

    try:
        assert session.query(SalesRecord).count() == 0
        assert session.query(ImportBatch).count() == 0

    finally:
        session.close()