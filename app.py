from pathlib import Path

import pandas as pd
import streamlit as st

from utils.audit_tools import (
    IMPORTANT_COLUMNS,
    calculate_risk_scores,
    calculate_summary,
    get_audit_findings,
    normalize_columns,
    validate_columns,
)
from utils.report_generator import dataframe_to_csv_download, generate_text_report


BASE_DIR = Path(__file__).parent
LOGO_PATH = BASE_DIR / "assets" / "logo.png"
SAMPLE_PATH = BASE_DIR / "sample_data" / "users_sample.csv"


st.set_page_config(
    page_title="Access Audit by mrachcore",
    page_icon="AA",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_custom_css():
    """Add custom dark dashboard styling to the Streamlit app."""
    st.markdown(
        """
        <style>
        :root {
            --bg: #07111f;
            --panel: #0d1b2e;
            --panel-soft: #10243b;
            --border: rgba(115, 178, 255, 0.18);
            --text: #e6edf7;
            --muted: #9fb1c7;
            --cyan: #2dd4ff;
            --blue: #60a5fa;
            --amber: #f5b942;
            --red: #ff5b6e;
            --green: #3ddc97;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(45, 212, 255, 0.13), transparent 32rem),
                linear-gradient(135deg, #07111f 0%, #0a1728 48%, #09101c 100%);
            color: var(--text);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #081323 0%, #0d1b2e 100%);
            border-right: 1px solid var(--border);
        }

        [data-testid="stSidebar"] img {
            border-radius: 8px;
        }

        h1, h2, h3 {
            color: #f4f8ff;
            letter-spacing: 0;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .hero-card, .info-card, .metric-card, .terminal-box {
            background: rgba(13, 27, 46, 0.84);
            border: 1px solid var(--border);
            border-radius: 8px;
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.24);
        }

        .hero-card {
            padding: 1.4rem 1.5rem;
            margin-bottom: 1.3rem;
        }

        .hero-title {
            font-size: 2.5rem;
            font-weight: 800;
            margin: 0;
            color: #f8fbff;
        }

        .hero-subtitle {
            color: var(--cyan);
            font-weight: 700;
            margin-top: 0.2rem;
        }

        .hero-tagline, .muted-text {
            color: var(--muted);
        }

        .info-card {
            padding: 1rem;
            min-height: 8.4rem;
            margin-bottom: 1rem;
        }

        .info-card h3 {
            font-size: 1.02rem;
            margin: 0 0 0.55rem 0;
        }

        .metric-card {
            padding: 1rem;
            border-left: 4px solid var(--cyan);
            min-height: 7rem;
        }

        .metric-label {
            color: var(--muted);
            font-size: 0.86rem;
            text-transform: uppercase;
            letter-spacing: 0.04rem;
        }

        .metric-value {
            font-size: 2rem;
            font-weight: 800;
            color: #ffffff;
            line-height: 1.1;
        }

        .metric-help {
            color: var(--muted);
            font-size: 0.86rem;
            margin-top: 0.35rem;
        }

        .badge {
            display: inline-block;
            padding: 0.22rem 0.55rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            border: 1px solid rgba(255, 255, 255, 0.14);
        }

        .badge-low { background: rgba(61, 220, 151, 0.16); color: var(--green); }
        .badge-medium { background: rgba(245, 185, 66, 0.16); color: var(--amber); }
        .badge-high { background: rgba(255, 126, 57, 0.16); color: #ff9a62; }
        .badge-critical { background: rgba(255, 91, 110, 0.16); color: var(--red); }
        .badge-info { background: rgba(45, 212, 255, 0.14); color: var(--cyan); }

        .terminal-box {
            padding: 1rem;
            font-family: Consolas, Monaco, monospace;
            color: #c6f6ff;
            white-space: pre-wrap;
            border-left: 4px solid var(--blue);
        }

        .stButton > button, .stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid rgba(45, 212, 255, 0.34);
            background: linear-gradient(135deg, rgba(37, 99, 235, 0.95), rgba(8, 145, 178, 0.95));
            color: white;
            font-weight: 700;
        }

        .stDataFrame, [data-testid="stTable"] {
            border: 1px solid var(--border);
            border-radius: 8px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title, subtitle="by mrachcore", tagline=None):
    """Render the main page header."""
    if tagline is None:
        tagline = "Local user access audit dashboard for CSV-based account reviews"

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
            <div class="hero-tagline">{tagline}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label, value, help_text="", color="cyan"):
    """Render a metric card with a small accent color."""
    color_map = {
        "cyan": "#2dd4ff",
        "blue": "#60a5fa",
        "amber": "#f5b942",
        "red": "#ff5b6e",
        "green": "#3ddc97",
    }
    border_color = color_map.get(color, color_map["cyan"])

    st.markdown(
        f"""
        <div class="metric-card" style="border-left-color: {border_color};">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-help">{help_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(text, level="info"):
    """Render a compact status badge."""
    st.markdown(f'<span class="badge badge-{level.lower()}">{text}</span>', unsafe_allow_html=True)


def render_terminal_box(text):
    """Render text in a report-style terminal box."""
    st.markdown(f'<div class="terminal-box">{text}</div>', unsafe_allow_html=True)


def render_info_card(title, body):
    """Render a small dashboard explanation card."""
    st.markdown(
        f"""
        <div class="info-card">
            <h3>{title}</h3>
            <p class="muted-text">{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_current_df():
    """Read the uploaded dataframe from session state."""
    return st.session_state.get("audit_df")


def show_no_data_message():
    st.info("Upload a CSV file or load the included sample data first.")


def load_dataframe_from_file(file_object):
    """Read, validate, and normalize an uploaded CSV file."""
    df = pd.read_csv(file_object)
    if df.empty:
        raise ValueError("The CSV file is empty.")
    return normalize_columns(df)


def store_dataframe(df, source_name):
    """Save dataframe and source name for all pages."""
    st.session_state.audit_df = df
    st.session_state.source_name = source_name


def dashboard_page():
    left, right = st.columns([1, 4])
    with left:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), use_container_width=True)
    with right:
        render_header("Access Audit")

    st.write(
        "A local dashboard for reviewing user account lists and detecting access risks from CSV files."
    )

    cards = [
        ("CSV upload", "Load exported user lists without connecting to production systems."),
        ("Inactive user detection", "Highlight disabled or inactive accounts that need review."),
        ("Admin account review", "Find privileged accounts by role text for focused checks."),
        ("Duplicate account detection", "Spot duplicate usernames and email addresses quickly."),
        ("Missing data checks", "Find missing usernames, emails, departments, and login dates."),
        ("Audit report export", "Download a simple text report and risk table for documentation."),
    ]

    for row_start in range(0, len(cards), 3):
        columns = st.columns(3)
        for column, (title, body) in zip(columns, cards[row_start : row_start + 3]):
            with column:
                render_info_card(title, body)

    st.subheader("How To Use")
    st.markdown(
        """
        1. Upload CSV
        2. Review detected columns
        3. Run audit checks
        4. Export report
        """
    )


def upload_data_page():
    render_header("Upload Data")

    st.write("Upload a CSV file with account data, or use the included sample file.")

    uploaded_file = st.file_uploader("Upload user CSV", type=["csv"])
    sample_clicked = st.button("Load Included Sample CSV")

    if sample_clicked:
        try:
            sample_df = load_dataframe_from_file(SAMPLE_PATH)
            store_dataframe(sample_df, "users_sample.csv")
            st.success("Sample CSV loaded successfully.")
        except Exception as error:
            st.error(f"Could not load sample data: {error}")

    if uploaded_file is not None:
        try:
            uploaded_df = load_dataframe_from_file(uploaded_file)
            store_dataframe(uploaded_df, uploaded_file.name)
            st.success("CSV uploaded and normalized successfully.")
        except pd.errors.EmptyDataError:
            st.error("The CSV file is empty or could not be read.")
        except pd.errors.ParserError:
            st.error("The CSV file looks invalid. Please check the separator and file format.")
        except Exception as error:
            st.error(f"Could not process this CSV file: {error}")

    df = get_current_df()
    if df is None:
        show_no_data_message()
        return

    validation = validate_columns(df)
    missing_columns = validation["missing"]

    metric_columns = st.columns(3)
    with metric_columns[0]:
        render_metric_card("Rows", len(df), "Total accounts in file", "blue")
    with metric_columns[1]:
        render_metric_card("Detected Columns", len(df.columns), "Columns after normalization", "cyan")
    with metric_columns[2]:
        render_metric_card("Missing Important Columns", len(missing_columns), "Expected audit fields", "amber")

    st.subheader("Detected Columns")
    st.write(", ".join(validation["available"]))

    if missing_columns:
        st.warning(
            "Missing important columns: "
            + ", ".join(missing_columns)
            + ". The app will still run checks that are possible."
        )
    else:
        st.success("All important columns were detected.")

    st.subheader("Data Preview")
    st.dataframe(df.head(25), use_container_width=True)


def audit_checks_page():
    render_header("Audit Checks")
    df = get_current_df()
    if df is None:
        show_no_data_message()
        return

    threshold_days = st.slider("Stale login threshold in days", 30, 365, 90, step=15)
    st.session_state.threshold_days = threshold_days

    findings = get_audit_findings(df, threshold_days)

    check_descriptions = {
        "duplicate_usernames": "Same username appears more than once.",
        "duplicate_emails": "Same email address appears more than once.",
        "missing_usernames": "Username field is empty or unavailable.",
        "missing_emails": "Email field is empty or unavailable.",
        "missing_departments": "Department field is empty or unavailable.",
        "inactive_users": "Status contains inactive or disabled.",
        "admin_users": "Role contains admin, administrator, or superuser.",
        "guest_users": "Role or department contains guest or external.",
        "stale_users": f"Last login is older than {threshold_days} days.",
        "no_last_login": "Last login field is empty or unavailable.",
        "old_never_logged": "Account was created more than one year ago and has no login date.",
    }

    metric_items = [
        ("Duplicate Usernames", "duplicate_usernames", "amber"),
        ("Duplicate Emails", "duplicate_emails", "amber"),
        ("Missing Usernames", "missing_usernames", "red"),
        ("Missing Emails", "missing_emails", "red"),
        ("Missing Departments", "missing_departments", "amber"),
        ("Inactive Users", "inactive_users", "red"),
        ("Admin Users", "admin_users", "blue"),
        ("Guest/External", "guest_users", "amber"),
        ("Stale Users", "stale_users", "red"),
        ("No Last Login", "no_last_login", "amber"),
        ("Old Never Logged", "old_never_logged", "red"),
    ]

    for row_start in range(0, len(metric_items), 4):
        columns = st.columns(4)
        for column, (label, key, color) in zip(columns, metric_items[row_start : row_start + 4]):
            with column:
                render_metric_card(label, len(findings[key]), check_descriptions[key], color)

    st.subheader("Finding Tables")
    for label, key, _ in metric_items:
        with st.expander(f"{label} ({len(findings[key])})"):
            st.write(check_descriptions[key])
            if findings[key].empty:
                st.success("No findings for this check.")
            else:
                st.dataframe(findings[key], use_container_width=True)


def risk_overview_page():
    render_header("Risk Overview")
    df = get_current_df()
    if df is None:
        show_no_data_message()
        return

    threshold_days = st.session_state.get("threshold_days", 90)
    risk_df = calculate_risk_scores(df, threshold_days)
    st.session_state.risk_df = risk_df

    distribution = risk_df["risk_level"].value_counts().reindex(
        ["Low", "Medium", "High", "Critical"], fill_value=0
    )

    columns = st.columns(4)
    colors = {"Low": "green", "Medium": "amber", "High": "amber", "Critical": "red"}
    for column, level in zip(columns, ["Low", "Medium", "High", "Critical"]):
        with column:
            render_metric_card(level, int(distribution[level]), "Accounts by risk level", colors[level])

    st.subheader("Risk Distribution")
    st.bar_chart(distribution)

    st.subheader("Top 10 Riskiest Accounts")
    st.dataframe(risk_df.head(10), use_container_width=True)

    st.subheader("Full Risk Table")
    render_status_badge("Low 0-2", "low")
    render_status_badge("Medium 3-5", "medium")
    render_status_badge("High 6-8", "high")
    render_status_badge("Critical 9+", "critical")
    st.dataframe(risk_df, use_container_width=True)


def reports_page():
    render_header("Reports")
    df = get_current_df()
    if df is None:
        show_no_data_message()
        return

    threshold_days = st.session_state.get("threshold_days", 90)
    risk_df = st.session_state.get("risk_df")
    if risk_df is None:
        risk_df = calculate_risk_scores(df, threshold_days)
        st.session_state.risk_df = risk_df

    summary = calculate_summary(df, threshold_days)
    report_text = generate_text_report(summary, risk_df, threshold_days)

    metric_columns = st.columns(4)
    with metric_columns[0]:
        render_metric_card("Total Users", summary["total_users"], "Rows reviewed", "blue")
    with metric_columns[1]:
        render_metric_card("Inactive Users", summary["inactive_users"], "Inactive or disabled", "red")
    with metric_columns[2]:
        render_metric_card("Admin Users", summary["admin_users"], "Privileged accounts", "amber")
    with metric_columns[3]:
        render_metric_card("Stale Users", summary["stale_users"], "Older than threshold", "red")

    st.subheader("Report Preview")
    render_terminal_box(report_text)

    st.download_button(
        "Download TXT Report",
        data=report_text,
        file_name="access_audit_report.txt",
        mime="text/plain",
    )

    st.download_button(
        "Download Risk Table CSV",
        data=dataframe_to_csv_download(risk_df),
        file_name="access_audit_risk_table.csv",
        mime="text/csv",
    )


def about_page():
    render_header("About Access Audit")
    st.write(
        "Access Audit is a local CSV-based user access review dashboard created as part of my learning path during my Ausbildung as Fachinformatiker fuer Systemintegration."
    )

    st.subheader("Purpose")
    st.markdown(
        """
        - Review account lists
        - Identify access risks
        - Support audit preparation
        - Generate simple reports
        """
    )

    st.subheader("Skills")
    skill_columns = st.columns(4)
    skills = [
        "Python",
        "Streamlit",
        "pandas",
        "CSV Analysis",
        "Access Review",
        "IAM Basics",
        "Reporting",
        "Sysadmin Tools",
    ]
    for index, skill in enumerate(skills):
        with skill_columns[index % 4]:
            render_status_badge(skill, "info")

    st.subheader("Project Link")
    st.markdown("[GitHub placeholder](https://github.com/mrachcore/access-audit)")

    st.subheader("Disclaimer")
    st.warning(
        "This tool does not connect to real Active Directory or any production system. It only analyzes uploaded CSV files locally."
    )


def render_sidebar():
    """Render sidebar logo, branding, and navigation."""
    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), use_container_width=True)
        st.markdown("### Access Audit")
        st.caption("by mrachcore")
        st.caption("Local CSV access review")

        page = st.radio(
            "Navigation",
            ["Dashboard", "Upload Data", "Audit Checks", "Risk Overview", "Reports", "About"],
        )

        st.markdown("---")
        current_source = st.session_state.get("source_name", "No CSV loaded")
        st.caption(f"Data source: {current_source}")
        return page


def main():
    apply_custom_css()

    if "threshold_days" not in st.session_state:
        st.session_state.threshold_days = 90

    page = render_sidebar()

    if page == "Dashboard":
        dashboard_page()
    elif page == "Upload Data":
        upload_data_page()
    elif page == "Audit Checks":
        audit_checks_page()
    elif page == "Risk Overview":
        risk_overview_page()
    elif page == "Reports":
        reports_page()
    elif page == "About":
        about_page()


if __name__ == "__main__":
    main()
