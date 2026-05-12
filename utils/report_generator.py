from datetime import datetime
from io import StringIO


def generate_text_report(summary, risk_df, threshold_days):
    """Build a plain text report that can be downloaded from Streamlit."""
    audit_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    top_risk_accounts = risk_df.head(10)

    lines = [
        "Access Audit Report",
        "by mrachcore",
        "",
        f"Audit date/time: {audit_time}",
        f"Stale login threshold: {threshold_days} days",
        "",
        "Summary",
        "-------",
        f"Total users: {summary.get('total_users', 0)}",
        f"Active users: {summary.get('active_users', 0)}",
        f"Inactive users: {summary.get('inactive_users', 0)}",
        f"Admin users: {summary.get('admin_users', 0)}",
        f"Stale users: {summary.get('stale_users', 0)}",
        f"Duplicate usernames: {summary.get('duplicate_usernames', 0)}",
        f"Duplicate emails: {summary.get('duplicate_emails', 0)}",
        f"Missing fields: {summary.get('missing_fields', 0)}",
        "",
        "Top Risk Accounts",
        "-----------------",
    ]

    if top_risk_accounts.empty:
        lines.append("No accounts found.")
    else:
        for _, row in top_risk_accounts.iterrows():
            username = row.get("username", "unknown")
            email = row.get("email", "unknown")
            score = row.get("risk_score", 0)
            level = row.get("risk_level", "Low")
            factors = row.get("risk_factors", "")
            lines.append(f"- {username} ({email}) | Score: {score} | Level: {level} | {factors}")

    lines.extend(
        [
            "",
            "Disclaimer",
            "----------",
            "This tool analyzes uploaded CSV files locally. It does not connect to real Active Directory or any production system.",
        ]
    )

    return "\n".join(lines)


def dataframe_to_csv_download(df):
    """Convert a dataframe to CSV text for Streamlit download buttons."""
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue()
