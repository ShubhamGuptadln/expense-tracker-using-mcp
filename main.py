from fastmcp import FastMCP
import json
import os
from datetime import datetime, timedelta
from db import init_db, execute, fetch_all

mcp = FastMCP("ExpenseTracker")

CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

# ---------------- INIT ----------------
init_db()


# ---------------- UTIL ----------------
def load_categories():
    with open(CATEGORIES_PATH, "r") as f:
        return json.load(f)


def normalize_input(category, subcategory):
    """Convert natural language → system categories"""

    category_map = {
        "transport": ["transport", "travel", "cab", "uber", "ola", "ride"],
        "food": ["food", "restaurant", "eat", "meal"],
        "shopping": ["shopping", "buy", "clothes"]
    }

    subcategory_map = {
        "cab_ride_hailing": ["cab", "uber", "ola", "ride"],
        "groceries": ["grocery", "vegetables", "fruits"],
        "fuel": ["petrol", "diesel"]
    }

    category_lower = category.lower()
    subcategory_lower = subcategory.lower()

    for key, values in category_map.items():
        if category_lower in values:
            category = key

    for key, values in subcategory_map.items():
        if subcategory_lower in values:
            subcategory = key

    if not subcategory:
        subcategory = "other"

    return category, subcategory


def validate_category(category, subcategory):
    data = load_categories()
    return category in data and subcategory in data[category]


def parse_date(date_str):
    """Handle 'yesterday', 'today' etc."""
    if date_str.lower() == "today":
        return datetime.now().strftime("%Y-%m-%d")
    elif date_str.lower() == "yesterday":
        return (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    return date_str


# ---------------- CREATE ----------------
@mcp.tool()
def add_expense(date: str, amount: float, category: str, subcategory: str = "", note: str = ""):
    """Add expense (supports natural language)"""

    date = parse_date(date)
    category, subcategory = normalize_input(category, subcategory)

    if not validate_category(category, subcategory):
        return {
            "error": "Invalid category/subcategory",
            "available_categories": load_categories()
        }

    cur = execute(
        "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
        (date, amount, category, subcategory, note)
    )

    return {
        "status": "created",
        "id": cur.lastrowid,
        "category_used": category,
        "subcategory_used": subcategory
    }


# ---------------- READ ----------------
@mcp.tool()
def list_expenses(start_date: str, end_date: str):
    return fetch_all("""
    SELECT * FROM expenses
    WHERE date BETWEEN ? AND ?
    ORDER BY date DESC
    """, (start_date, end_date))


# ---------------- UPDATE ----------------
@mcp.tool()
def update_expense(expense_id: int, amount: float = None, note: str = None):
    updates = []
    params = []

    if amount is not None:
        updates.append("amount = ?")
        params.append(amount)

    if note is not None:
        updates.append("note = ?")
        params.append(note)

    if not updates:
        return {"error": "Nothing to update"}

    params.append(expense_id)

    execute(f"UPDATE expenses SET {', '.join(updates)} WHERE id = ?", params)
    return {"status": "updated"}


# ---------------- DELETE ----------------
@mcp.tool()
def delete_expense(expense_id: int):
    execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    return {"status": "deleted"}


# ---------------- SEARCH ----------------
@mcp.tool()
def search_expenses(keyword: str):
    return fetch_all("""
    SELECT * FROM expenses
    WHERE note LIKE ? OR category LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))


# ---------------- SUMMARY ----------------
@mcp.tool()
def summarize_by_category(start_date: str, end_date: str):
    return fetch_all("""
    SELECT category, SUM(amount) as total
    FROM expenses
    WHERE date BETWEEN ? AND ?
    GROUP BY category
    ORDER BY total DESC
    """, (start_date, end_date))


@mcp.tool()
def monthly_summary(year: int, month: int):
    month_str = f"{year}-{month:02d}"

    result = fetch_all("""
    SELECT SUM(amount) as total
    FROM expenses
    WHERE date LIKE ?
    """, (f"{month_str}%",))

    return {"month": month_str, "total": result[0]["total"] or 0}


# ---------------- TOP ----------------
@mcp.tool()
def top_categories(limit: int = 5):
    return fetch_all("""
    SELECT category, SUM(amount) as total
    FROM expenses
    GROUP BY category
    ORDER BY total DESC
    LIMIT ?
    """, (limit,))


# ---------------- RESOURCE ----------------
@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    with open(CATEGORIES_PATH, "r") as f:
        return f.read()


# ---------------- RUN ----------------
if __name__ == "__main__":
    mcp.run()