import streamlit as st
import requests
import json
import pandas as pd
from datetime import date

# ==========================================
# 🎨 Modern Gradient Background + UI Styling
# ==========================================
# 🎨 Elegant Dark Theme Styling
# ==========================================

# ==========================================
# 🎨 Light Professional Theme Styling
# ==========================================
st.markdown("""
    <style>
    /* 🌤 Main App Background */
    [data-testid="stAppViewContainer"] {
        background: #f8f9fa;
        color: #222;
        font-family: 'Segoe UI', 'Poppins', sans-serif;
    }

    /* 🧭 Sidebar Styling */
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #ddd;
        color: #333;
    }

    /* 🎯 Headings */
    h1, h2, h3 {
        text-align: center;
        font-weight: 600;
        color: #0078d7;
    }

    /* 💠 Metric Cards */
    .metric-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 18px 28px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        text-align: center;
        margin: 12px;
        border: 1px solid #eee;
        transition: transform 0.2s ease, box-shadow 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 18px rgba(0, 120, 215, 0.15);
    }

    /* 🔘 Buttons */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #0078d7, #00b4d8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 25px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 3px 10px rgba(0, 120, 215, 0.3);
    }
    div.stButton > button:first-child:hover {
        background: linear-gradient(90deg, #006bb3, #0096c7);
        transform: translateY(-2px);
    }

    /* 🖋 Input Fields */
    input, select, textarea {
        background-color: #fff !important;
        color: #000 !important;
        border: 1px solid #ccc !important;
        border-radius: 8px !important;
    }
    .stTextInput > div > div > input {
        background-color: #fff !important;
        color: #000 !important;
    }

    /* 🧾 Selectbox */
    .stSelectbox div[data-baseweb="select"] {
        background-color: #fff;
        color: #000;
    }

    /* 🧩 Tables */
    table {
        border-collapse: collapse;
        width: 100%;
    }
    th {
        background-color: #0078d7;
        color: #fff;
        padding: 10px;
    }
    td {
        background-color: #ffffff;
        padding: 10px;
        color: #333;
        border-bottom: 1px solid #eee;
    }

    /* 📊 Charts */
    .stPlotlyChart, .stBarChart, .stVegaLiteChart {
        background-color: #fff;
        border-radius: 10px;
        padding: 10px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }

    /* ✏️ Labels */
    label, .stTextInput label, .stPasswordInput label {
        color: #000000 !important;
        font-weight: 500;
    }
    </style>
""", unsafe_allow_html=True)



# ==========================================
# 🔹 Odoo Connection Configuration
# ==========================================
ODOO_URL = "https://testoig1.odoo.com"
ODOO_DB = "oig1-25stagaug06-22633127"


# ==========================================
# 🔹 Authenticate Odoo User
# ==========================================
def authenticate_user(username, password):
    url = f"{ODOO_URL}/jsonrpc"
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "common",
            "method": "login",
            "args": [ODOO_DB, username, password],
        },
        "id": 1,
    }
    res = requests.post(url, data=json.dumps(payload), headers={"Content-Type": "application/json"}).json()
    return res.get("result")


# ==========================================
# 🔹 Generic RPC Call
# ==========================================
def odoo_rpc_call(model, method, args, kwargs=None):
    if kwargs is None:
        kwargs = {}
    uid = st.session_state.get("uid")
    if not uid:
        st.error("❌ Please log in again.")
        st.stop()
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [ODOO_DB, uid, st.session_state["password"], model, method, args, kwargs],
        },
        "id": 1,
    }
    res = requests.post(f"{ODOO_URL}/jsonrpc", data=json.dumps(payload), headers={"Content-Type": "application/json"}).json()
    
    return res.get("result", [])




# ==========================================
# 🔹 Compute Totals (Fixed for Balance Sheet)
# ==========================================
def compute_total_for_accounts(account_ids, date_range, calc_type="income"):
    if not account_ids:
        return 0.0

    domain = [
        ("account_id", "in", account_ids),
        ("date", ">=", date_range[0]),
        ("date", "<=", date_range[1]),
        ("parent_state", "=", "posted"),
    ]
    groups = odoo_rpc_call(
        "account.move.line",
        "read_group",
        [domain, ["account_id", "debit", "credit"], ["account_id"]],
        {"lazy": False},
    )

    total = 0
    for g in groups:
        debit, credit = g.get("debit", 0), g.get("credit", 0)

        # ✅ Correct logic based on Odoo standard
        if calc_type in ["asset"]:
            total += (debit - credit)
        elif calc_type in ["liability", "equity"]:
            total += (credit - debit)
        elif calc_type in ["income", "other_income"]:
            total += (credit - debit)
        else:  # expenses etc.
            total += (debit - credit)
    return total



# ==========================================
# 🔹 Fetch Profit & Loss Data
# ==========================================
def get_profit_and_loss(selected_year):
    start_date, end_date = f"{selected_year}-01-01", f"{selected_year}-12-31"
    date_range = (start_date, end_date)

    income_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "in", ["income", "income_other"])]], {"fields": ["id"]})
    cogs_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense_direct_cost")]], {"fields": ["id"]})
    expense_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense")]], {"fields": ["id"]})
    depreciation_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense_depreciation")]], {"fields": ["id"]})

    total_income = compute_total_for_accounts([a["id"] for a in income_accounts], date_range, "income")
    total_cogs = compute_total_for_accounts([a["id"] for a in cogs_accounts], date_range, "expense")
    total_expense = compute_total_for_accounts([a["id"] for a in expense_accounts], date_range, "expense")
    total_depreciation = compute_total_for_accounts([a["id"] for a in depreciation_accounts], date_range, "expense")

    gross_profit = total_income - total_cogs
    operating_income = gross_profit - total_expense
    net_income = operating_income - total_depreciation

    return {
        "year": selected_year,
        "total_income": total_income,
        "total_cogs": total_cogs,
        "gross_profit": gross_profit,
        "total_expense": total_expense,
        "total_depreciation": total_depreciation,
        "operating_income": operating_income,
        "net_income": net_income,
    }


# ==========================================
# 🔹 Balance Sheet (Corrected to match Odoo)
# ==========================================
def get_balance_sheet(selected_date):
    start_date = "2000-01-01"
    end_date = selected_date
    date_range = (start_date, end_date)

    # Account type groups as per Odoo
    asset_types = ["asset_current", "asset_non_current", "asset_cash", "asset_receivable", "asset_prepayments", "asset_fixed"]
    liability_types = ["liability_current", "liability_non_current", "liability_payable", "liability_credit_card"]

    # ✅ Include all Odoo-equity-related accounts
    equity_types = [
        "equity", "equity_unaffected", "equity_current_earnings",
        "income", "income_other", "expense", "expense_direct_cost"
    ]

    # Fetch accounts
    asset_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", asset_types)]], {"fields": ["id"]})
    liability_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", liability_types)]], {"fields": ["id"]})
    equity_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", equity_types)]], {"fields": ["id"]})

    # Compute totals
    total_assets = compute_total_for_accounts([a["id"] for a in asset_accounts], date_range, "asset")
    total_liabilities = compute_total_for_accounts([a["id"] for a in liability_accounts], date_range, "liability")
    total_equity = compute_total_for_accounts([a["id"] for a in equity_accounts], date_range, "equity")

    balance_difference = total_assets - (total_liabilities + total_equity)

    return {
        "date": selected_date,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": total_equity,
        "balance_difference": balance_difference
    }



# ==========================================
# 🔹 Login Page
# ==========================================
def login_page():
    st.markdown("<h2>🔐 Login to Odoo Finance Dashboard</h2>", unsafe_allow_html=True)
    username = st.text_input("📧 Odoo Email")
    password = st.text_input("🔑 Odoo Password", type="password")

    if st.button("Login"):
        uid = authenticate_user(username, password)
        if uid:
            st.session_state.update({"uid": uid, "username": username, "password": password, "page": "home"})
            st.success("✅ Login successful! Redirecting...")
            st.rerun()
        else:
            st.error("❌ Invalid credentials. Please try again.")


# ==========================================
# 🔹 Home Dashboard
# ==========================================
def home_dashboard():
    st.markdown(f"<h1>🏠 Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("Select an option to view reports:")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💼 Profit & Loss Report"):
            st.session_state["page"] = "pnl"
            st.rerun()
    with col2:
        if st.button("📘 Balance Sheet"):
            st.session_state["page"] = "balance_sheet"
            st.rerun()
    with col3:
        if st.button("🚪 Logout"):
            for k in ["uid", "username", "password", "page"]:
                st.session_state.pop(k, None)
            st.success("✅ Logged out successfully.")
            st.rerun()


# ==========================================
# 🔹 Profit & Loss Page
# ==========================================
def pnl_page():
    st.markdown("<h1>💰 Profit & Loss Report</h1>", unsafe_allow_html=True)
    if st.button("⬅️ Back to Dashboard"):
        st.session_state["page"] = "home"
        st.rerun()

    year = st.selectbox("📅 Select Year", list(range(2020, date.today().year + 1)), index=len(list(range(2020, date.today().year + 1))) - 1)

    if st.button("📊 Generate Report"):
        with st.spinner("Fetching data..."):
            data = get_profit_and_loss(year)
            st.success(f"✅ Report for {year} generated!")

            # ---- Summary Cards ----
            col1, col2, col3 = st.columns(3)
            col1.markdown(f"<div class='metric-card'><b style='color:#008000;'>Income</b><br>₹ {data['total_income']:,.2f}</div>", unsafe_allow_html=True)
            col2.markdown(f"<div class='metric-card'><b>COGS</b><br>₹ {data['total_cogs']:,.2f}</div>", unsafe_allow_html=True)
            col3.markdown(f"<div class='metric-card'><b>Gross Profit</b><br>₹ {data['gross_profit']:,.2f}</div>", unsafe_allow_html=True)

            col4, col5, col6 = st.columns(3)
            col4.markdown(f"<div class='metric-card'><b style='color:red;'>Total Expenses</b><br>₹ {data['total_expense']:,.2f}</div>", unsafe_allow_html=True)
            col5.markdown(f"<div class='metric-card'><b>Operating Income</b><br>₹ {data['operating_income']:,.2f}</div>", unsafe_allow_html=True)
            color = "green" if data["net_income"] >= 0 else "red"
            col6.markdown(f"<div class='metric-card'><b>Net Income</b><br><span style='color:{color};'>₹ {data['net_income']:,.2f}</span></div>", unsafe_allow_html=True)

# ==========================================
# 🔹 Balance Sheet Page
# ==========================================
def balance_sheet_page():
    st.markdown("<h1>📘 Balance Sheet</h1>", unsafe_allow_html=True)
    if st.button("⬅️ Back to Dashboard"):
        st.session_state["page"] = "home"
        st.rerun()

    selected_date = st.date_input("📅 Select Date", value=date.today())
    if st.button("📊 Generate Balance Sheet"):
        with st.spinner("Fetching Balance Sheet..."):
            data = get_balance_sheet(str(selected_date))
            st.success(f"✅ Balance Sheet as of {selected_date}")

            col1, col2, col3 = st.columns(3)
            col1.markdown(f"<div class='metric-card'><b style='color:#00b4d8;'>Total Assets</b><br>₹ {data['total_assets']:,.2f}</div>", unsafe_allow_html=True)
            col2.markdown(f"<div class='metric-card'><b style='color:#ff4d4d;'>Total Liabilities</b><br>₹ {data['total_liabilities']:,.2f}</div>", unsafe_allow_html=True)
            col3.markdown(f"<div class='metric-card'><b style='color:#ffaa00;'>Total Equity</b><br>₹ {data['total_equity']:,.2f}</div>", unsafe_allow_html=True)

            st.markdown(f"<div class='metric-card'><b>⚖️ Balance Difference</b><br>₹ {data['balance_difference']:,.2f}</div>", unsafe_allow_html=True)



# ==========================================
# 🔹 Routing
# ==========================================
if "uid" not in st.session_state:
    login_page()
else:
    page = st.session_state.get("page", "home")
    if page == "pnl":
        pnl_page()
    elif page == "balance_sheet":
        balance_sheet_page()
    else:
        home_dashboard()
