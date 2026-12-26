import os
import sqlite3
from pathlib import Path
from datetime import date, datetime
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Society Maintenance Billing", page_icon="🏢", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "society-data.csv"
DB_PATH = BASE_DIR / "society_billing.db"
MAINTENANCE_AMOUNT = 1000

st.title("🏢 SOCIETY MAINTENANCE BILLING")
st.caption("Resident bill enquiry and society payment management")

def get_admin_password():
    try:
        return st.secrets["ADMIN_PASSWORD"]
    except Exception:
        return os.getenv("ADMIN_PASSWORD", "")

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flat_no TEXT NOT NULL,
            owner TEXT NOT NULL,
            wing TEXT,
            month TEXT NOT NULL,
            amount INTEGER NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            paid_at TEXT,
            UNIQUE(flat_no, month)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS member_access (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flat_no TEXT,
            owner TEXT,
            access_date TEXT
        )
    """)
    conn.commit()
    return conn

@st.cache_data
def load_residents(path, modified):
    data = pd.read_csv(path)
    required = {"Flat No", "Owner"}
    if not required.issubset(data.columns):
        raise ValueError("society-data.csv must contain Flat No and Owner columns.")
    if "Wing" not in data.columns:
        data["Wing"] = data["Flat No"].astype(str).str.split("-").str[0]
    for col in ["Flat No", "Owner", "Wing"]:
        data[col] = data[col].astype(str).str.strip()
    return data.drop_duplicates(subset=["Flat No"])

if not CSV_PATH.exists():
    st.error("Missing society-data.csv. Place it in the same GitHub folder as billing.py.")
    st.stop()

try:
    residents = load_residents(str(CSV_PATH), CSV_PATH.stat().st_mtime)
except Exception as exc:
    st.error(f"Could not load resident data: {exc}")
    st.stop()

conn = get_connection()
today = date.today()
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Create the current month's bill once per flat; existing payment records are preserved.
for row in residents.to_dict("records"):
    conn.execute("""
        INSERT OR IGNORE INTO bills
        (flat_no, owner, wing, month, amount, due_date, status)
        VALUES (?, ?, ?, ?, ?, ?, 'Pending')
    """, (row["Flat No"], row["Owner"], row["Wing"],
          f"{today.year}-{today.month:02d}",
          MAINTENANCE_AMOUNT,
          str(today.replace(day=10))))
conn.commit()

menu = st.sidebar.radio("Menu", ["My Bills", "Payments"])
st.sidebar.markdown("---")
st.sidebar.caption(f"Residents loaded: {len(residents)}")

if menu == "My Bills":
    st.subheader("👤 My Billing Details")
    col1, col2 = st.columns(2)
    with col1:
        selected_owner = st.selectbox("Select Owner", residents["Owner"].tolist())
    with col2:
        owner_flats = residents.loc[residents["Owner"] == selected_owner, "Flat No"].tolist()
        selected_flat = st.selectbox("Select Flat No", owner_flats)

    if st.button("View Bills", type="primary"):
        valid = residents[(residents["Owner"] == selected_owner) &
                          (residents["Flat No"] == selected_flat)]
        if valid.empty:
            st.error("Invalid Flat No or Owner Name combination.")
        else:
            conn.execute(
                "INSERT INTO member_access (flat_no, owner, access_date) VALUES (?, ?, ?)",
                (selected_flat, selected_owner, datetime.now().isoformat(timespec="seconds")))
            conn.commit()
            bills = pd.read_sql_query(
                "SELECT flat_no AS 'Flat No', owner AS Owner, month AS Month, amount AS Amount, "
                "due_date AS 'Due Date', status AS Status, paid_at AS 'Paid At' "
                "FROM bills WHERE flat_no=? ORDER BY month DESC",
                conn, params=(selected_flat,))
            paid = bills[bills["Status"] == "Paid"]
            pending = bills[bills["Status"] == "Pending"]
            a, b = st.columns(2)
            a.success(f"💸 Total Paid: ₹{int(paid['Amount'].sum()):,}")
            b.error(f"⚠️ Total Pending: ₹{int(pending['Amount'].sum()):,}")
            st.divider()
            st.subheader("✅ Paid Bills")
            st.dataframe(paid, use_container_width=True, hide_index=True)
            st.subheader("⚠️ Pending Bills")
            st.dataframe(pending, use_container_width=True, hide_index=True)
            st.download_button("Download My Bills (CSV)", bills.to_csv(index=False).encode("utf-8"),
                               file_name=f"{selected_flat}_bills.csv", mime="text/csv")

elif menu == "Payments":
    st.subheader("💰 Admin Payment Panel")
    admin_password = get_admin_password()
    if not admin_password:
        st.error("Admin password is not configured. Add ADMIN_PASSWORD in Streamlit App Settings → Secrets.")
        st.stop()
    password = st.text_input("Admin Password", type="password")
    if password == admin_password:
        st.success("Admin access granted")
        all_bills = pd.read_sql_query(
            "SELECT id, flat_no AS 'Flat No', owner AS Owner, month AS Month, amount AS Amount, "
            "due_date AS 'Due Date', status AS Status FROM bills ORDER BY month DESC, flat_no",
            conn)
        total_pending = int(all_bills.loc[all_bills["Status"] == "Pending", "Amount"].sum())
        total_paid = int(all_bills.loc[all_bills["Status"] == "Paid", "Amount"].sum())
        a, b = st.columns(2)
        a.metric("Total Paid", f"₹{total_paid:,}")
        b.metric("Total Pending", f"₹{total_pending:,}")
        pending = all_bills[all_bills["Status"] == "Pending"]
        if pending.empty:
            st.success("No pending bills.")
        else:
            st.dataframe(pending.drop(columns=["id"]), use_container_width=True, hide_index=True)
            selected_flat = st.selectbox("Select Flat", sorted(pending["Flat No"].unique()))
            if st.button("Mark All Pending as Paid", type="primary"):
                now = datetime.now().isoformat(timespec="seconds")
                cur = conn.execute(
                    "UPDATE bills SET status='Paid', paid_at=? WHERE flat_no=? AND status='Pending'",
                    (now, selected_flat))
                conn.commit()
                st.success(f"{cur.rowcount} payment(s) updated for {selected_flat}.")
                st.rerun()
        st.subheader("All Bills")
        st.dataframe(all_bills.drop(columns=["id"]), use_container_width=True, hide_index=True)
        st.download_button("Download Society Report (CSV)", all_bills.to_csv(index=False).encode("utf-8"),
                           file_name="society_billing_report.csv", mime="text/csv")
    elif password:
        st.error("Incorrect admin password.")
    else:
        st.info("Enter the admin password to manage payments.")

conn.close()
