# backend/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import date
import requests
import json

# ==========================================
# 🔹 Odoo Connection Config
# ==========================================
ODOO_URL = "https://testoig1.odoo.com"
ODOO_DB = "oig1-25stagnov14-25595867"

# ==========================================
# FastAPI App + CORS
# ==========================================
app = FastAPI()

origins = [
    "http://localhost:5173",  # React Vite frontend
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# Request Models
# ==========================================
class LoginRequest(BaseModel):
    username: str
    password: str

class PnLRequest(BaseModel):
    year: int
    uid: int
    password: str

class BalanceSheetRequest(BaseModel):
    selected_date: str
    uid: int
    password: str

# ==========================================
# 🔹 Odoo JSON-RPC Functions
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

def odoo_rpc_call(model, method, args, uid, password, kwargs=None):
    if kwargs is None:
        kwargs = {}
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [ODOO_DB, uid, password, model, method, args, kwargs],
        },
        "id": 1,
    }
    res = requests.post(f"{ODOO_URL}/jsonrpc", data=json.dumps(payload), headers={"Content-Type": "application/json"}).json()
    return res.get("result", [])

def compute_total_for_accounts(account_ids, date_range, uid, password, calc_type="income"):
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
        uid,
        password,
        {"lazy": False},
    )

    total = 0
    for g in groups:
        debit, credit = g.get("debit", 0), g.get("credit", 0)
        if calc_type in ["asset"]:
            total += (debit - credit)
        elif calc_type in ["liability", "equity"]:
            total += (credit - debit)
        elif calc_type in ["income", "other_income"]:
            total += (credit - debit)
        else:  # expenses
            total += (debit - credit)
    return total

# ==========================================
# 🔹 API Endpoints
# ==========================================

@app.post("/api/login")
def login(request: LoginRequest):
    uid = authenticate_user(request.username, request.password)
    if not uid:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"uid": uid, "username": request.username}


@app.post("/api/profit-loss")
def profit_loss(request: PnLRequest):
    year = request.year
    start_date, end_date = f"{year}-01-01", f"{year}-12-31"
    date_range = (start_date, end_date)

    # Fetch accounts
    income_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "in", ["income", "income_other"])]], request.uid, request.password, {"fields": ["id"]})
    cogs_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense_direct_cost")]], request.uid, request.password, {"fields": ["id"]})
    expense_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense")]], request.uid, request.password, {"fields": ["id"]})
    depreciation_accounts = odoo_rpc_call("account.account", "search_read",
        [[("account_type", "=", "expense_depreciation")]], request.uid, request.password, {"fields": ["id"]})

    total_income = compute_total_for_accounts([a["id"] for a in income_accounts], date_range, request.uid, request.password, "income")
    total_cogs = compute_total_for_accounts([a["id"] for a in cogs_accounts], date_range, request.uid, request.password, "expense")
    total_expense = compute_total_for_accounts([a["id"] for a in expense_accounts], date_range, request.uid, request.password, "expense")
    total_depreciation = compute_total_for_accounts([a["id"] for a in depreciation_accounts], date_range, request.uid, request.password, "expense")

    gross_profit = total_income - total_cogs
    operating_income = gross_profit - total_expense
    net_income = operating_income - total_depreciation

    return {
        "year": year,
        "total_income": total_income,
        "total_cogs": total_cogs,
        "gross_profit": gross_profit,
        "total_expense": total_expense,
        "total_depreciation": total_depreciation,
        "operating_income": operating_income,
        "net_income": net_income
    }


@app.post("/api/balance-sheet")
def balance_sheet(request: BalanceSheetRequest):
    start_date = "2000-01-01"
    end_date = request.selected_date
    date_range = (start_date, end_date)

    asset_types = ["asset_current", "asset_non_current", "asset_cash", "asset_receivable", "asset_prepayments", "asset_fixed"]
    liability_types = ["liability_current", "liability_non_current", "liability_payable", "liability_credit_card"]
    equity_types = ["equity", "equity_unaffected", "equity_current_earnings", "income", "income_other", "expense", "expense_direct_cost"]

    asset_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", asset_types)]], request.uid, request.password, {"fields": ["id"]})
    liability_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", liability_types)]], request.uid, request.password, {"fields": ["id"]})
    equity_accounts = odoo_rpc_call("account.account", "search_read", [[("account_type", "in", equity_types)]], request.uid, request.password, {"fields": ["id"]})

    total_assets = compute_total_for_accounts([a["id"] for a in asset_accounts], date_range, request.uid, request.password, "asset")
    total_liabilities = compute_total_for_accounts([a["id"] for a in liability_accounts], date_range, request.uid, request.password, "liability")
    total_equity = compute_total_for_accounts([a["id"] for a in equity_accounts], date_range, request.uid, request.password, "equity")

    balance_difference = total_assets - (total_liabilities + total_equity)

    return {
        "date": request.selected_date,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": total_equity,
        "balance_difference": balance_difference
    }
