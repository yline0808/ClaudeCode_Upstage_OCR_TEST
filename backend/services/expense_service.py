import json
import os
from datetime import date
from typing import Optional

DATA_FILE = os.path.join(os.path.dirname(__file__), "../data/expenses.json")


def _read_all() -> list:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_all(expenses: list) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)


def save_expense(expense: dict) -> dict:
    expenses = _read_all()
    expenses.append(expense)
    _write_all(expenses)
    return expense


def get_expenses(from_date: Optional[date] = None, to_date: Optional[date] = None) -> list:
    expenses = _read_all()
    if from_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") >= str(from_date)]
    if to_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") <= str(to_date)]
    return sorted(expenses, key=lambda e: e.get("receipt_date", ""), reverse=True)


def delete_expense(expense_id: str) -> bool:
    expenses = _read_all()
    filtered = [e for e in expenses if e.get("id") != expense_id]
    if len(filtered) == len(expenses):
        return False
    _write_all(filtered)
    return True


def update_expense(expense_id: str, updates: dict) -> Optional[dict]:
    expenses = _read_all()
    for i, expense in enumerate(expenses):
        if expense.get("id") == expense_id:
            expenses[i] = {**expense, **updates, "id": expense_id}
            _write_all(expenses)
            return expenses[i]
    return None


def get_summary(month: Optional[str] = None) -> dict:
    expenses = _read_all()

    if month:
        expenses = [e for e in expenses if e.get("receipt_date", "").startswith(month)]

    total = sum(e.get("total_amount", 0) for e in expenses)

    today = date.today()
    current_month = today.strftime("%Y-%m")
    monthly = sum(
        e.get("total_amount", 0)
        for e in _read_all()
        if e.get("receipt_date", "").startswith(current_month)
    )

    by_category: dict = {}
    for e in expenses:
        cat = e.get("category") or "기타"
        by_category[cat] = by_category.get(cat, 0) + e.get("total_amount", 0)

    return {
        "total_amount": total,
        "monthly_amount": monthly,
        "count": len(expenses),
        "by_category": by_category,
    }
