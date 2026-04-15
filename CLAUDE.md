# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

**영수증 지출 관리 앱 (Receipt Expense Tracker)** — Upstage Vision LLM으로 영수증 이미지/PDF를 OCR 파싱하여 구조화된 지출 데이터로 저장·조회하는 1일 스프린트 경량 웹 앱. DB 없이 JSON 파일 기반 저장.

## 개발 명령어

### 백엔드 (Python FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 프론트엔드 (React + Vite)
```bash
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build
```

### OCR 수동 테스트
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@images/starbucks.jpg"
```

## 프로젝트 구조 (예정)

```
receipt-tracker/
├── frontend/              # React 18 + Vite 5 + TailwindCSS 3 + Axios
│   └── src/
│       ├── pages/         # Dashboard, UploadPage, ExpenseDetail
│       ├── components/    # SummaryCard, ExpenseCard, DropZone, ParsePreview, Modal, Toast, Badge
│       └── api/           # Axios 인스턴스 (client.js)
├── backend/               # Python FastAPI + LangChain + Upstage
│   ├── main.py
│   ├── routers/           # upload.py, expenses.py
│   ├── services/          # ocr_service.py, expense_service.py
│   └── data/expenses.json
├── vercel.json
└── images/                # 테스트용 샘플 영수증 12장
```

## 아키텍처

### LangChain OCR 처리 흐름
1. 영수증 파일 → PIL/pdf2image → Base64 인코딩
2. `LangChain Chain` → `ChatUpstage` (Vision LLM, 모델: `document-digitization-vision`)
   - System Prompt: "JSON 형식으로만 응답"
3. LangChain `OutputParser` → 구조화된 dict
4. `backend/data/expenses.json`에 append 저장

### API 엔드포인트
| 메서드 | 경로 | 설명 |
|--------|------|------|
| `POST` | `/api/upload` | 영수증 업로드 → OCR 파싱 → 저장 → JSON 반환 |
| `GET` | `/api/expenses` | 목록 조회 (`?from=&to=` 날짜 필터) |
| `DELETE` | `/api/expenses/{id}` | UUID로 삭제 |
| `PUT` | `/api/expenses/{id}` | 파싱 데이터 수정 |
| `GET` | `/api/summary` | 합계 및 카테고리 통계 (`?month=`) |

### 지출 데이터 스키마
```json
{
  "id": "uuid-v4",
  "created_at": "ISO-8601 UTC",
  "store_name": "이마트 강남점",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM",
  "category": "식료품",
  "items": [{ "name": "", "quantity": 1, "unit_price": 0, "total_price": 0 }],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "신용카드",
  "raw_image_path": "uploads/receipt_*.jpg"
}
```

## 환경 변수

| 변수명 | 용도 | 설정 위치 |
|--------|------|----------|
| `UPSTAGE_API_KEY` | Upstage Vision LLM 인증 | Vercel 환경변수 / `.env` |
| `VITE_API_BASE_URL` | 프론트에서 사용할 백엔드 URL | Vercel (프론트 빌드 시 주입) |
| `DATA_FILE_PATH` | expenses.json 저장 경로 | Vercel (백엔드) |

## 핵심 제약사항: Vercel 파일시스템

Vercel 서버리스 함수는 **요청마다 파일시스템이 초기화**되므로 `expenses.json`이 유지되지 않는다. 아래 중 하나를 선택:

| 방안 | 난이도 | 설명 |
|------|--------|------|
| 브라우저 `localStorage` 병행 저장 | ⭐ 쉬움 | 프론트에서 영속성 유지 |
| Railway / Render 배포 | ⭐⭐ 보통 | 일반 서버로 파일시스템 유지 |
| Vercel KV (Redis) | ⭐⭐ 보통 | Vercel 내장 키-값 저장소 |

## Vercel 배포 설정

```json
{
  "builds": [
    { "src": "frontend/package.json", "use": "@vercel/static-build" },
    { "src": "backend/main.py", "use": "@vercel/python" }
  ],
  "routes": [
    { "src": "/api/(.*)", "dest": "backend/main.py" },
    { "src": "/(.*)", "dest": "frontend/dist/$1" }
  ]
}
```

## UI 페이지 구성

- `/` — 대시보드: `SummaryCard` + `FilterBar` + `ExpenseList`
- `/upload` — `DropZone` + `ProgressBar` + `ParsePreview` (저장 전 수정 가능)
- `/expense/:id` — `ReceiptImage` + `EditForm` + 삭제 버튼

디자인: TailwindCSS, 주 색상 `indigo-600`, 폰트 `Pretendard`/`Noto Sans KR`, 반응형 그리드 (1→2→3열)

## 샘플 영수증 (`images/`)

OCR 테스트용 12장: emart, starbucks(×2), cu, gs25(PDF), 롯데백화점, lotteria, ikea, uniqlo, cgv, megabox, 의료영수증, 택시영수증
