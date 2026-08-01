import pandas as pd
import numpy as np


def profile_dataset(df):
    rows, columns = df.shape

    missing = df.isnull().sum()
    missing_percent = (missing / max(rows, 1) * 100).round(2)

    duplicates = int(df.duplicated().sum())

    column_info = []

    for col in df.columns:
        column_info.append({
            "column": str(col),
            "dtype": str(df[col].dtype),
            "missing": int(missing[col]),
            "missing_percent": float(missing_percent[col]),
            "unique_values": int(df[col].nunique(dropna=True))
        })

    return {
        "rows": int(rows),
        "columns": int(columns),
        "duplicates": duplicates,
        "column_info": column_info
    }


def detect_outliers(df):
    result = {}

    numeric_columns = df.select_dtypes(include=np.number).columns

    for col in numeric_columns:
        clean = df[col].dropna()

        if len(clean) == 0:
            continue

        q1 = clean.quantile(0.25)
        q3 = clean.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = clean[
            (clean < lower_bound) |
            (clean > upper_bound)
        ]

        result[str(col)] = {
            "count": int(len(outliers)),
            "percentage": round(
                len(outliers) / len(clean) * 100, 2
            )
        }

    return result