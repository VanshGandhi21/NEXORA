import pandas as pd
import pytest

from nexora.etl.csv_processor import validate_data, transform_data


def test_valid_csv_data():

    data = pd.DataFrame({
        "product_name": ["Laptop", "Mouse"],
        "quantity": [2, 3],
        "price": [50000, 500]
    })

    result = validate_data(data)

    assert len(result) == 2
    assert result["product_name"].tolist() == ["Laptop", "Mouse"]
    assert result["quantity"].tolist() == [2, 3]

    import pytest


def test_decimal_quantity_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2.5],
        "price": [50000]
    })

    with pytest.raises(ValueError, match="Quantity must be a whole number"):
        validate_data(data)

def test_infinite_price_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2],
        "price": [float("inf")]
    })

    with pytest.raises(ValueError, match="Price contains invalid numeric values"):
        validate_data(data)

def test_missing_columns_rejected():

    data = pd.DataFrame({
        "product_name": ["Laptop"],
        "quantity": [2]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_data(data)


def test_empty_product_name_rejected():

    data = pd.DataFrame({
        "product_name": ["   "],
        "quantity": [2],
        "price": [50000]
    })

    with pytest.raises(ValueError, match="Product name cannot be empty"):
        validate_data(data)