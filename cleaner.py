import pandas as pd
import numpy as np


def clean_dataset(df):
    cleaned_df = df.copy()

    actions = []

    # Remove duplicates
    duplicate_count = cleaned_df.duplicated().sum()

    if duplicate_count > 0:
        cleaned_df = cleaned_df.drop_duplicates()

        actions.append(
            f"Removed {duplicate_count} duplicate rows."
        )

    # Handle missing values
    for column in cleaned_df.columns:

        missing_count = cleaned_df[column].isnull().sum()

        if missing_count == 0:
            continue

        # Numeric columns -> median
        if pd.api.types.is_numeric_dtype(cleaned_df[column]):

            median_value = cleaned_df[column].median()

            cleaned_df[column] = (
                cleaned_df[column].fillna(median_value)
            )

            actions.append(
                f"Filled {missing_count} missing values "
                f"in {column} using median ({median_value})."
            )

        # Categorical columns -> mode
        else:

            mode = cleaned_df[column].mode()

            if not mode.empty:

                mode_value = mode.iloc[0]

                cleaned_df[column] = (
                    cleaned_df[column].fillna(mode_value)
                )

                actions.append(
                    f"Filled {missing_count} missing values "
                    f"in {column} using mode ({mode_value})."
                )

    return cleaned_df, actions