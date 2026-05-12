from datetime import datetime, timedelta

import pandas as pd


IMPORTANT_COLUMNS = [
    "username",
    "email",
    "department",
    "role",
    "status",
    "last_login",
    "created_at",
]


def normalize_columns(df):
    """Return a copy of the dataframe with simple, predictable column names."""
    clean_df = df.copy()
    clean_df.columns = (
        clean_df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    return clean_df


def validate_columns(df):
    """Check which expected columns are available and which are missing."""
    available = list(df.columns)
    missing = [column for column in IMPORTANT_COLUMNS if column not in available]
    return {
        "available": available,
        "missing": missing,
        "important_columns": IMPORTANT_COLUMNS,
    }


def _empty_like(df):
    """Create an empty dataframe with the same columns as the uploaded data."""
    return df.iloc[0:0].copy()


def _safe_text_series(df, column):
    """Return a text series even when a column is missing."""
    if column not in df.columns:
        return pd.Series("", index=df.index)
    return df[column].fillna("").astype(str).str.strip()


def _safe_date_series(df, column):
    """Convert a date column safely. Invalid or missing dates become NaT."""
    if column not in df.columns:
        return pd.Series(pd.NaT, index=df.index)
    return pd.to_datetime(df[column], errors="coerce")


def find_duplicates(df, column):
    """Find rows where the selected column value appears more than once."""
    if column not in df.columns:
        return _empty_like(df)

    values = _safe_text_series(df, column)
    duplicate_mask = values.ne("") & values.duplicated(keep=False)
    return df[duplicate_mask].copy()


def find_missing(df, column):
    """Find rows where the selected column is empty or not available."""
    if column not in df.columns:
        return df.copy()

    values = _safe_text_series(df, column)
    return df[values.eq("")].copy()


def find_inactive_users(df):
    """Find accounts where status contains inactive or disabled."""
    if "status" not in df.columns:
        return _empty_like(df)

    status = _safe_text_series(df, "status").str.lower()
    return df[status.str.contains("inactive|disabled", regex=True, na=False)].copy()


def find_admin_users(df):
    """Find privileged accounts based on role text."""
    if "role" not in df.columns:
        return _empty_like(df)

    role = _safe_text_series(df, "role").str.lower()
    return df[role.str.contains("admin|administrator|superuser", regex=True, na=False)].copy()


def find_guest_users(df):
    """Find guest or external accounts based on role or department text."""
    role = _safe_text_series(df, "role").str.lower()
    department = _safe_text_series(df, "department").str.lower()
    mask = role.str.contains("guest|external", regex=True, na=False) | department.str.contains(
        "guest|external", regex=True, na=False
    )
    return df[mask].copy()


def find_stale_users(df, threshold_days):
    """Find accounts where last_login is older than the selected threshold."""
    if "last_login" not in df.columns:
        return _empty_like(df)

    last_login = _safe_date_series(df, "last_login")
    cutoff_date = datetime.now() - timedelta(days=threshold_days)
    mask = last_login.notna() & (last_login < cutoff_date)
    return df[mask].copy()


def find_never_logged_old_accounts(df):
    """Find accounts older than one year where last_login is missing."""
    if "created_at" not in df.columns or "last_login" not in df.columns:
        return _empty_like(df)

    created_at = _safe_date_series(df, "created_at")
    last_login = _safe_date_series(df, "last_login")
    one_year_ago = datetime.now() - timedelta(days=365)
    mask = created_at.notna() & (created_at < one_year_ago) & last_login.isna()
    return df[mask].copy()


def get_audit_findings(df, threshold_days=90):
    """Run all checks and return the result tables in one dictionary."""
    return {
        "duplicate_usernames": find_duplicates(df, "username"),
        "duplicate_emails": find_duplicates(df, "email"),
        "missing_usernames": find_missing(df, "username"),
        "missing_emails": find_missing(df, "email"),
        "missing_departments": find_missing(df, "department"),
        "inactive_users": find_inactive_users(df),
        "admin_users": find_admin_users(df),
        "guest_users": find_guest_users(df),
        "stale_users": find_stale_users(df, threshold_days),
        "no_last_login": find_missing(df, "last_login"),
        "old_never_logged": find_never_logged_old_accounts(df),
    }


def calculate_summary(df, threshold_days=90):
    """Create simple summary counts for the dashboard and report."""
    findings = get_audit_findings(df, threshold_days)

    status = _safe_text_series(df, "status").str.lower()
    active_users = status.str.contains("active", na=False) & ~status.str.contains(
        "inactive|disabled", regex=True, na=False
    )

    missing_fields = (
        len(findings["missing_usernames"])
        + len(findings["missing_emails"])
        + len(findings["missing_departments"])
    )

    return {
        "total_users": len(df),
        "active_users": int(active_users.sum()) if "status" in df.columns else 0,
        "inactive_users": len(findings["inactive_users"]),
        "admin_users": len(findings["admin_users"]),
        "stale_users": len(findings["stale_users"]),
        "duplicate_usernames": len(findings["duplicate_usernames"]),
        "duplicate_emails": len(findings["duplicate_emails"]),
        "missing_fields": missing_fields,
    }


def calculate_risk_scores(df, threshold_days):
    """Calculate a simple risk score for each row in the uploaded CSV."""
    risk_df = df.copy()

    risk_df["risk_score"] = 0
    risk_df["risk_factors"] = ""

    inactive_indexes = find_inactive_users(df).index
    stale_indexes = find_stale_users(df, threshold_days).index
    admin_indexes = find_admin_users(df).index
    missing_email_indexes = find_missing(df, "email").index
    missing_department_indexes = find_missing(df, "department").index
    duplicate_username_indexes = find_duplicates(df, "username").index
    duplicate_email_indexes = find_duplicates(df, "email").index
    guest_indexes = find_guest_users(df).index
    no_last_login_indexes = find_missing(df, "last_login").index

    risk_rules = [
        (inactive_indexes, 3, "Inactive user"),
        (stale_indexes, 2, "Stale login"),
        (admin_indexes, 4, "Admin account"),
        (missing_email_indexes, 2, "Missing email"),
        (missing_department_indexes, 1, "Missing department"),
        (duplicate_username_indexes, 3, "Duplicate username"),
        (duplicate_email_indexes, 3, "Duplicate email"),
        (guest_indexes, 2, "Guest/external account"),
        (no_last_login_indexes, 2, "No last login"),
    ]

    for indexes, points, factor in risk_rules:
        risk_df.loc[indexes, "risk_score"] += points
        current_factors = risk_df.loc[indexes, "risk_factors"]
        risk_df.loc[indexes, "risk_factors"] = current_factors.apply(
            lambda value: f"{value}, {factor}" if value else factor
        )

    def level_from_score(score):
        if score >= 9:
            return "Critical"
        if score >= 6:
            return "High"
        if score >= 3:
            return "Medium"
        return "Low"

    risk_df["risk_level"] = risk_df["risk_score"].apply(level_from_score)
    return risk_df.sort_values(by="risk_score", ascending=False).reset_index(drop=True)
