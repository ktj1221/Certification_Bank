import io
import logging
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logger = logging.getLogger(__name__)


def generate_summary_pdf(summary_text: str) -> bytes:
    """요약 텍스트를 PDF 바이트로 반환합니다."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("요약", styles["Title"]),
        Spacer(1, 12),
        Paragraph(summary_text.replace("\n", "<br/>"), styles["Normal"]),
    ]
    doc.build(story)
    return buffer.getvalue()


def generate_quiz_pdf(questions: list) -> bytes:
    """문제 리스트를 PDF 바이트로 반환합니다."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("문제", styles["Title"]), Spacer(1, 12)]

    for idx, q in enumerate(questions, 1):
        story.append(Paragraph(f"{idx}. {q.question}", styles["Normal"]))
        for i, choice in enumerate(q.choices):
            mark = "★" if i == q.answer else " "
            story.append(Paragraph(f"  {mark} {chr(9312 + i)} {choice}", styles["Normal"]))
        story.append(Spacer(1, 12))

    doc.build(story)
    return buffer.getvalue()
