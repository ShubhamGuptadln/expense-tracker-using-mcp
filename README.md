# Expense Tracker

A simple expense tracking tool built with Python and FastMCP. Log, search, and analyze your expenses with natural language support and category breakdowns.

## Features
- Add expenses with date, amount, category, subcategory, and note
- Natural language support for categories (e.g., "uber" → transport)
- List, search, update, and delete expenses
- Summarize by category or month
- SQLite database for local storage

## Quick Start
1. Clone the repo:
   ```bash
   git clone https://github.com/yourusername/Expense-Tracker.git
   cd Expense-Tracker
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # or
   uv sync
   ```
3. Run the server:
   ```bash
   python main.py
   # or
   uv run fastmcp install claude-desktop main.py
   ```

## Architecture
```
main.py         # MCP server, tool definitions, category logic
│
db.py           # SQLite database helpers (init, execute, fetch)
│
categories.json # Category and subcategory mapping
│
expenses.db     # SQLite database (auto-created)
```
- **main.py**: Defines all expense tools and utilities
- **db.py**: Handles database connection and queries
- **categories.json**: Lists all categories and subcategories

## Example Usage
```python
add_expense("today", 50, "food", "groceries", "Weekly shopping")
list_expenses("2026-03-01", "2026-03-31")
monthly_summary(2026, 3)
```

## License
MIT (see LICENSE)
