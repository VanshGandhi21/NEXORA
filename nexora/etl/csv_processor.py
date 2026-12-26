import pandas as pd
import numpy as np
import hashlib
from ..database import SessionLocal
from ..models import SalesRecord, ImportBatch

def extract_csv(file_path):

    try:
        # Read CSV file using Pandas
        data = pd.read_csv(file_path)

        # Check whether the CSV is empty
        if data.empty:
            raise ValueError("The uploaded CSV file is empty.")

        return data

    except pd.errors.EmptyDataError:
        raise ValueError("The uploaded CSV file is empty.")

    except pd.errors.ParserError:
        raise ValueError("Unable to read the CSV file. Please check its format.")

    except UnicodeDecodeError:
        raise ValueError(
            "Unable to read the CSV file encoding. "
            "Please save it as UTF-8 and try again."
        )



def transform_data(data):

    # Create a copy to protect the original data
    data = data.copy()

    # Standardize column names
    data.columns = (
        data.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    if data.columns.duplicated().any():
        raise ValueError(
            "CSV contains duplicate column names after normalization."
        )

    # Remove completely empty rows
    data = data.dropna(how="all")

    # Remove duplicate rows
    data = data.drop_duplicates()

    if data.empty:
        raise ValueError("The CSV file contains no valid records.")

    # Remove extra spaces from text values
    for column in data.columns:
        data[column] = data[column].map(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
    )
        # data[column] = data[column].str.strip()

    return data



def validate_data(data):

    required_columns = [
        "product_name",
        "quantity",
        "price",
        "sale_date"
    ]

    # Check required columns
    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Convert numeric columns
    data["quantity"] = pd.to_numeric(
        data["quantity"], errors="coerce"
    )

    data["price"] = pd.to_numeric(
        data["price"], errors="coerce"
    )

    data["sale_date"] = pd.to_datetime(
        data["sale_date"],
        format="%Y-%m-%d",
        errors="coerce"
    )
    # Reject infinite numeric values
    if not np.isfinite(data["quantity"]).all():
        raise ValueError("Quantity contains invalid numeric values.")

    if not np.isfinite(data["price"]).all():
        raise ValueError("Price contains invalid numeric values.")

    if data["sale_date"].isnull().any():
        raise ValueError(
            "Sale date contains missing or invalid dates. "
            "Use YYYY-MM-DD format."
        )
    
    # Quantity must be a whole number
    if (data["quantity"] % 1 != 0).any():
        raise ValueError("Quantity must be a whole number.")

    # Check invalid values
    if data[required_columns].isnull().any().any():
        raise ValueError(
            "Some required fields contain missing or invalid values."
        )
    data["product_name"] = data["product_name"].astype("string").str.strip()

    if data["product_name"].isna().any() or data["product_name"].eq("").any():
        raise ValueError("Product name cannot be empty.")

    if (data["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")

    if (data["price"] <= 0).any():
        raise ValueError("Price must be greater than zero.")

    return data


def process_csv(file_path):

    # Step 1: Extract data
    data = extract_csv(file_path)

    # Step 2: Transform data
    data = transform_data(data)

    # Step 3: Validate data
    data = validate_data(data)

    return data

def calculate_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()



def load_sales_data(data, file_path, filename):

    session = SessionLocal()

    try:
        # Generate file fingerprint
        file_hash = calculate_file_hash(file_path)

        # Check whether this file was already imported
        existing_batch = session.query(ImportBatch).filter_by(
            file_hash=file_hash
        ).first()

        if existing_batch:
            raise ValueError(
                "This CSV file has already been imported."
            )

        # Insert sales records
        for _, row in data.iterrows():

            record = SalesRecord(
                product_name=row["product_name"],
                quantity=int(row["quantity"]),
                price=float(row["price"]),
                total_amount=float(row["quantity"] * row["price"]),
                sale_date=row["sale_date"].to_pydatetime()
            )

            session.add(record)

        # Track the imported file
        batch = ImportBatch(
            file_hash=file_hash,
            filename=filename,
            records_imported=len(data)
        )

        session.add(batch)
        session.commit()

        return len(data)

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()
