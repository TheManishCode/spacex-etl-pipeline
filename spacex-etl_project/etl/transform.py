import pandas as pd

def transform(df):
    # Select only useful columns
    df = df[["name", "date_utc", "success", "details"]]

    # Rename columns
    df = df.rename(columns={
        "name": "mission_name",
        "date_utc": "launch_date"
    })

    # Convert date format
    df["launch_date"] = pd.to_datetime(df["launch_date"])

    # Handle missing values
    df["success"] = df["success"].fillna(False)
    df["details"] = df["details"].fillna("No details available")

    print("\nCleaned data:")
    print(df)

    return df