import base64
import io
import os
import uuid
from datetime import datetime, timezone

from langchain_upstage import ChatUpstage
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser


SYSTEM_PROMPT = """You are a receipt OCR assistant. Extract structured data from receipt images.
Respond ONLY with valid JSON matching this schema exactly:
{
  "store_name": "string (required)",
  "receipt_date": "YYYY-MM-DD (required)",
  "receipt_time": "HH:MM or null",
  "category": "one of: 식료품, 외식, 교통, 쇼핑, 의료, 기타",
  "items": [
    {"name": "string", "quantity": number, "unit_price": number, "total_price": number}
  ],
  "subtotal": number,
  "discount": number,
  "tax": number,
  "total_amount": number (required),
  "payment_method": "string or null"
}
Use 0 for unknown numeric fields. Do not include any explanation outside JSON."""


def _image_to_base64(contents: bytes, content_type: str) -> str:
    return base64.b64encode(contents).decode("utf-8")


def _pdf_to_base64(contents: bytes) -> str:
    from pdf2image import convert_from_bytes
    from PIL import Image

    images = convert_from_bytes(contents, first_page=1, last_page=1)
    buf = io.BytesIO()
    images[0].save(buf, format="JPEG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


async def parse_receipt(contents: bytes, content_type: str, filename: str) -> dict:
    if content_type == "application/pdf":
        img_b64 = _pdf_to_base64(contents)
        media_type = "image/jpeg"
    else:
        img_b64 = _image_to_base64(contents, content_type)
        media_type = content_type

    llm = ChatUpstage(
        upstage_api_key=os.environ["UPSTAGE_API_KEY"],
        model_name="solar-vision-pro",
    )
    parser = JsonOutputParser()

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=[
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{media_type};base64,{img_b64}"},
                }
            ]
        ),
    ]

    response = llm.invoke(messages)
    parsed: dict = parser.invoke(response)

    parsed["id"] = str(uuid.uuid4())
    parsed["created_at"] = datetime.now(timezone.utc).isoformat()
    parsed["raw_image_path"] = f"uploads/{filename}"

    return parsed
