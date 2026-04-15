from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import date

from services.expense_service import (
    get_expenses,
    delete_expense,
    update_expense,
    get_summary,
)

router = APIRouter()


@router.get("/expenses")
def list_expenses(from_date: Optional[date] = None, to_date: Optional[date] = None):
    return get_expenses(from_date=from_date, to_date=to_date)


@router.delete("/expenses/{expense_id}")
def remove_expense(expense_id: str):
    deleted = delete_expense(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return {"message": "삭제되었습니다.", "id": expense_id}


@router.put("/expenses/{expense_id}")
def edit_expense(expense_id: str, body: dict):
    updated = update_expense(expense_id, body)
    if not updated:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return updated


@router.get("/summary")
def expense_summary(month: Optional[str] = None):
    return get_summary(month=month)
