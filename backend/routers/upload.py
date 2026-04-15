from fastapi import APIRouter, UploadFile, File, HTTPException

from services.ocr_service import parse_receipt
from services.expense_service import save_expense

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("/upload")
async def upload_receipt(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="JPG, PNG, PDF 파일만 업로드 가능합니다.")

    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="파일 크기는 10MB를 초과할 수 없습니다.")

    parsed = await parse_receipt(contents, file.content_type, file.filename)
    saved = save_expense(parsed)
    return saved
