import pandas as pd
import pytest

from nexora.etl.csv_processor import (
    validate_data,
    transform_data,
    extract_csv
)


def test_valid_csv_data():

    data = pd.DataFrame({
        "product_name": ["Laptop", "Mouse"],
        "quantity": [2, 3],
        "price": [50000, 500],
        "sale_date": ["2026-10-15", "2026-10-18"]
    })
    

    result = validate_data(data)

    assert len(result) == 2
    assert result["product_name"].tolist() == ["Laptop", "Mouse"]
    assert result["quantity"].tolist() == [2, 3]
    assert result["sale_date"].notna().all()

    import pytest


def test_decimal_quantity_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2.5],
        "price": [50000],
        "sale_date": ["2026-10-15"]
    })

    with pytest.raises(ValueError, match="Quantity must be a whole number"):
        validate_data(data)

def test_infinite_price_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2],
        "price": [float("inf")],
        "sale_date": ["2026-10-15"]
    })

    with pytest.raises(ValueError, match="Price contains invalid numeric values"):
        validate_data(data)

def test_missing_columns_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2],
        "price": [50000]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(data)


def test_empty_product_name_rejected():

    data = pd.DataFrame({
        "product_name": ["   "],
        "quantity": [2],
        "price": [50000],
        "sale_date": ["2026-10-15"]
    })

    with pytest.raises(ValueError, match="Product name cannot be empty"):
        validate_data(data)

def test_duplicate_rows_removed():

    data = pd.DataFrame({
        "product_name": ["Laptop", "Laptop", "Mouse"],
        "quantity": [2, 2, 3],
        "price": [50000, 50000, 500],
        "sale_date": ["2026-10-15", "2026-10-15", "2026-10-18"]
    })

    result = transform_data(data)

    assert len(result) == 2
    assert result["product_name"].tolist() == ["Laptop", "Mouse"]

def test_column_names_normalized():

    data = pd.DataFrame({
        " Product Name ": [" Laptop "],
        "Quantity ": [2],
        " PRICE ": [50000],
        " Sale Date ": ["2026-10-15"]
    })

    result = transform_data(data)

    assert "product_name" in result.columns
    assert "quantity" in result.columns
    assert "price" in result.columns
    assert result["product_name"].iloc[0] == "Laptop"
    assert "sale_date" in result.columns

def test_empty_rows_removed():

    data = pd.DataFrame({
        "product_name": ["Laptop", None, "Mouse"],
        "quantity": [2, None, 3],
        "price": [50000, None, 500],
        "sale_date": ["2026-10-15", None, "2026-10-18"]
    })

    result = transform_data(data)

    assert len(result) == 2
    assert result["product_name"].tolist() == ["Laptop", "Mouse"]

def test_csv_extraction(tmp_path):

    csv_file = tmp_path / "sales.csv"

    csv_file.write_text(
        "product_name,quantity,price,sale_date\n"
        "Laptop,2,50000,2026-10-15\n"
        "Mouse,3,500,2026-10-18",
        encoding="utf-8"
    )

    result = extract_csv(csv_file)

    assert len(result) == 2
    assert result["product_name"].tolist() == ["Laptop", "Mouse"]
    assert result["quantity"].tolist() == [2, 3]

def test_empty_csv_rejected(tmp_path):

    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_csv(csv_file)

def test_invalid_sale_date_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2],
        "price": [50000],
        "sale_date": ["invalid-date"]
    })

    with pytest.raises(ValueError, match="Sale date contains missing or invalid dates"):
        validate_data(data)

def test_missing_sale_date_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2],
        "price": [50000],
        "sale_date": [None]
    })

    with pytest.raises(ValueError, match="Sale date contains missing or invalid dates"):
        validate_data(data)

def test_csv_with_only_empty_rows_rejected():

    data = pd.DataFrame({
        "product_name": [None, None],
        "quantity": [None, None],
        "price": [None, None],
        "sale_date": [None, None]
    })

    with pytest.raises(
        ValueError,
        match="CSV file contains no valid records"
    ):
        transform_data(data)

def test_duplicate_column_names_rejected():

    data = pd.DataFrame(
        [["Laptop", "Mouse", 2, 50000, "2026-10-15"]],
        columns=[
            "Product Name",
            "product_name",
            "quantity",
            "price",
            "sale_date"
        ]
    )

    with pytest.raises(
        ValueError,
        match="duplicate column names after normalization"
    ):
        transform_data(data)

def test_invalid_csv_encoding_rejected(monkeypatch):

    def raise_encoding_error(*args, **kwargs):
        raise UnicodeDecodeError(
            "utf-8",
            b"\xff",
            0,
            1,
            "invalid start byte"
        )

    monkeypatch.setattr(pd, "read_csv", raise_encoding_error)

    with pytest.raises(ValueError, match="encoding"):
        extract_csv("invalid.csv")
        