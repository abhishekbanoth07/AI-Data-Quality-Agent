def calculate_quality_score(df, profile, outliers):
    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        return 0, {}

    # Missing values
    missing_cells = int(df.isnull().sum().sum())
    missing_ratio = missing_cells / total_cells

    # Duplicate rows
    duplicate_ratio = (
        profile["duplicates"] / max(len(df), 1)
    )

    # Outliers
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    total_numeric_values = sum(
        int(df[col].notna().sum())
        for col in numeric_columns
    )

    total_outliers = sum(
        item["count"]
        for item in outliers.values()
    )

    outlier_ratio = (
        total_outliers / total_numeric_values
        if total_numeric_values
        else 0
    )

    # Penalties
    missing_penalty = min(
        40,
        missing_ratio * 100
    )

    duplicate_penalty = min(
        30,
        duplicate_ratio * 100
    )

    outlier_penalty = min(
        30,
        outlier_ratio * 100
    )

    score = (
        100
        - missing_penalty
        - duplicate_penalty
        - outlier_penalty
    )

    score = round(
        max(0, min(100, score)),
        2
    )

    penalties = {
        "missing_penalty": round(
            missing_penalty, 2
        ),
        "duplicate_penalty": round(
            duplicate_penalty, 2
        ),
        "outlier_penalty": round(
            outlier_penalty, 2
        )
    }

    return score, penalties