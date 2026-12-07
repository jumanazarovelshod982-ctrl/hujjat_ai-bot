from io import BytesIO
import fitz
from PIL import Image
from docx import Document

def pdf_text(data: bytes) -> str:
    doc = fitz.open(stream=data, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        txt = page.get_text("text").strip()
        if txt:
            pages.append(f"--- {i+1}-sahifa ---\n{txt}")
    return "\n\n".join(pages)

def image_to_jpeg(data: bytes) -> bytes:
    img = Image.open(BytesIO(data)).convert("RGB")
    out = BytesIO()
    img.save(out, format="JPEG", quality=90)
    return out.getvalue()

def make_docx(text: str) -> bytes:
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    out = BytesIO()
    doc.save(out)
    return out.getvalue()
