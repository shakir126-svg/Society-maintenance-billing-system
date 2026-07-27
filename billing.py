import streamlit as st
import pandas as pd
from datetime import date, datetime
import sqlite3
import random
st.title("SOCIETY MAINTENANCE BILLING")
st.set_page_config(page_title="Society Maintenance Billing")

# ---------------- CONSTANT ----------------
MAINTENANCE_AMOUNT = 1000
CSV_PATH = "C:\\\\Users\\\\shaki\\\\Downloads\\\\Society project\\\\society-data.csv"

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect("society_billing.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS member_access (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flat_no TEXT,
    owner TEXT,
    access_date TEXT
)
""")
conn.commit()

# ---------------- LOAD FLATS ----------------
if "flats" not in st.session_state:
    st.session_state.flats = pd.read_csv(CSV_PATH).to_dict("records")

if "bills" not in st.session_state:
    st.session_state.bills = []

if "payments" not in st.session_state:
    st.session_state.payments = []

# ---------------- AUTO BILL GENERATION ----------------
months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
today = date.today()
current_month_index = today.month - 1

if not st.session_state.bills:
    for f in st.session_state.flats:
        available_months = months[:current_month_index]
        if available_months:
            paid_count = random.randint(0, len(available_months))
            paid_months = random.sample(available_months, paid_count)
        else:
            paid_months = []

        for month in months[:current_month_index + 1]:
            st.session_state.bills.append({
                "Flat No": f["Flat No"],
                "Owner": f["Owner"],
                "Month": month,
                "Amount": MAINTENANCE_AMOUNT,
                "Due Date": str(today.replace(day=10)),
                "Status": "Paid" if month in paid_months else "Pending"
            })

# Initialize session state for selections
if "selected_owner" not in st.session_state:
    st.session_state.selected_owner = ""
if "selected_flat" not in st.session_state:
    st.session_state.selected_flat = ""

# ---------------- OWNERS AND FLATS LISTS ----------------
owners = [
    "Rahul Sharma", "Amit Verma", "Suresh Patil", "Rakesh Gupta", "Vijay Singh",
    "Anil Kumar", "Sunil Joshi", "Mahesh Iyer", "Prakash Rao", "Deepak Mehta",
    "Rohit Kulkarni", "Nitin Deshmukh", "Sanjay Pawar", "Kiran Jadhav", "Ashok Naik",
    "Manoj Tiwari", "Alok Mishra", "Pankaj Saxena", "Vikas Malhotra", "Harish Bansal",
    "Arun Nair", "Biju Menon", "Shyam Pillai", "Girish Shetty", "Ramesh Gowda",
    "Balaji Srinivasan", "Sathish Kumar", "Karthik Subramanian", "Ravi Shankar", "Narayan Prasad",
    "Ajay Yadav", "Santosh Pandey", "Brijesh Dubey", "Shailesh Jain", "Naveen Agarwal",
    "Kapil Goyal", "Manish Singhal", "Akhilesh Tripathi", "Abhishek Sharma", "Mohit Arora",
    "Saurabh Shukla", "Neeraj Chopra", "Varun Saxena", "Piyush Goyal", "Rajat Malhotra",
    "Nikhil Jain", "Apoorv Gupta", "Tarun Mittal", "Yogesh Patil", "Hemant Deshpande",
    "Sachin More", "Swapnil Bhosale", "Amol Shinde", "Umesh Sawant", "Dattatray Kale",
    "Pravin Chavan", "Shubham Kulkarni", "Akshay Patil", "Ganesh Pawar", "Rahul More",
    "Siddharth Joshi", "Omkar Desai", "Tejas Kulkarni", "Mayur Jagtap", "Nilesh Rane",
    "Sanket Patil", "Rushikesh Pawar", "Aditya Bhandari", "Kunal Shah", "Harshad Mehta",
    "Devendra Fadnavis", "Nitin Gadkari", "Yashwant Deshmukh", "Prakash Chavan", "Milind Joshi",
    "Sameer Kulkarni", "Rajesh Patole", "Vinayak More", "Sudhir Naik", "Amar Jadhav"
]

flats = [
    "A-101", "A-102", "A-103", "A-104", "A-105", "A-106", "A-107", "A-108", "A-109", "A-110",
    "A-111", "A-112", "A-113", "A-114", "A-115", "A-116", "A-117", "A-118", "A-119", "A-120",
    "A-121", "A-122", "A-123", "A-124", "A-125", "A-126", "A-127", "A-128", "A-129", "A-130",
    "A-131", "A-132", "A-133", "A-134", "A-135", "A-136", "A-137", "A-138", "A-139", "A-140",
    "B-201", "B-202", "B-203", "B-204", "B-205", "B-206", "B-207", "B-208", "B-209", "B-210",
    "B-211", "B-212", "B-213", "B-214", "B-215", "B-216", "B-217", "B-218", "B-219", "B-220",
    "B-221", "B-222", "B-223", "B-224", "B-225", "B-226", "B-227", "B-228", "B-229", "B-230",
    "B-231", "B-232", "B-233", "B-234", "B-235", "B-236", "B-237", "B-238", "B-239", "B-240"
]

# ---------------- MENU ----------------
menu = st.sidebar.radio("Menu", ["My Bills", "Payments"])

# ===================== MY BILLS =====================
if menu == "My Bills":
    st.subheader("👤 My Billing Details")
    
    col1, col2 = st.columns(2)
    with col1:
        selected_owner = st.selectbox("Select Owner", owners, 
                                     index=owners.index(st.session_state.selected_owner) if st.session_state.selected_owner in owners else 0,
                                     key="owner_select")
    with col2:
        selected_flat = st.selectbox("Select Flat No", flats,
                                    index=flats.index(st.session_state.selected_flat) if st.session_state.selected_flat in flats else 0,
                                    key="flat_select")
    
    # Update session state
    st.session_state.selected_owner = selected_owner
    st.session_state.selected_flat = selected_flat
    
    st.write("**Selected:**", selected_owner, " | ", selected_flat)

    if st.button("View Bills"):
        # Fixed: Use correct variable names
        valid = [
            f for f in st.session_state.flats
            if f["Flat No"].lower() == selected_flat.lower()
            and f["Owner"].lower() == selected_owner.lower()
        ]

        if not valid:
            st.error("❌ Invalid Flat No or Owner Name combination")
        else:
            # Log access
            c.execute(
                "INSERT INTO member_access (flat_no, owner, access_date) VALUES (?, ?, ?)",
                (selected_flat, selected_owner, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
            conn.commit()

            # Filter user bills
            user_bills = [
                b for b in st.session_state.bills
                if b["Flat No"].lower() == selected_flat.lower()
            ]

            paid = [b for b in user_bills if b["Status"] == "Paid"]
            pending = [b for b in user_bills if b["Status"] == "Pending"]

            total_paid = sum(b["Amount"] for b in paid)
            total_pending = sum(b["Amount"] for b in pending)

            col1, col2 = st.columns(2)
            col1.success(f"💸 Total Paid: ₹{total_paid:,}")
            col2.error(f"⚠️ Total Pending: ₹{total_pending:,}")

            st.divider()

            st.subheader("✅ Paid Bills")
            if paid:
                st.dataframe(pd.DataFrame(paid), use_container_width=True)
            else:
                st.info("No payments made yet")

            st.subheader("⚠️ Pending Bills")
            if pending:
                st.dataframe(pd.DataFrame(pending), use_container_width=True)
            else:
                st.success("No pending dues 🎉")

# ===================== PAYMENTS (ADMIN) =====================
elif menu == "Payments":
    st.subheader("💰 Admin Payment Panel")

    ADMIN_PASSWORD = "Shakir@123"
    password = st.text_input("Admin Password", type="password")

    if password == ADMIN_PASSWORD:
        pending = [b for b in st.session_state.bills if b["Status"] == "Pending"]

        if not pending:
            st.success("✅ No pending bills")
        else:
            df = pd.DataFrame(pending)
            flat = st.selectbox("Select Flat", df["Flat No"].unique())

            if st.button("Mark All Pending as Paid"):
                updated_count = 0
                for b in st.session_state.bills:
                    if b["Flat No"] == flat and b["Status"] == "Pending":
                        b["Status"] = "Paid"
                        updated_count += 1

                st.success(f"✅ {updated_count} payments updated successfully")
                
                # Refresh pending bills
                pending = [b for b in st.session_state.bills if b["Status"] == "Pending"]
                if not pending:
                    st.success("🎉 All bills cleared!")
    else:
        st.warning("🔒 Enter correct admin password")

# Close connection when app ends
if 'conn' in locals():
    conn.close()