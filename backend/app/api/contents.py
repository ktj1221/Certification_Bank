import json
import os
import logging

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io

from app.database import get_db
from app.schemas.content import ContentResponse, SummaryResponse
from app.schemas.question import QuestionResponse
from app.services.content_service import create_content, get_content_or_404
from app.services.pdf_service import generate_summary_pdf, generate_quiz_pdf
from app.models.content import Content, ProcessingStatus
from app.models.question import Question
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/contents", tags=["contents"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".doc", ".docx"}


def _process_sync(content: Content, db: Session):
    """SYNC_MODE=true 일 때 Celery 없이 직접 처리합니다."""
    from celery_worker.utils.parser import extract_text
    from celery_worker.utils.generator import generate_summary, generate_questions

    try:
        content.status = ProcessingStatus.processing
        db.commit()

        raw_text = extract_text(content.file_path)
        summary = generate_summary(raw_text)
        questions = generate_questions(raw_text)

        content.summary_text = summary
        content.status = ProcessingStatus.completed
        db.commit()

        for q in questions:
            question = Question(
                content_id=content.id,
                question=q["question"],
                choices=json.dumps(q["choices"], ensure_ascii=False),
                answer=q["answer"],
                explanation=q.get("explanation"),
            )
            db.add(question)
        db.commit()
    except Exception as e:
        logger.error(f"동기 처리 실패: {e}")
        content.status = ProcessingStatus.failed
        db.commit()
        raise


@router.post("/upload", response_model=ContentResponse, status_code=201)
def upload_content(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """파일을 업로드합니다. SYNC_MODE=true면 즉시 처리, 아니면 Celery 큐에 등록합니다."""
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다.")

    content = create_content(db, file)

    if settings.SYNC_MODE:
        _process_sync(content, db)
        db.refresh(content)
    else:
        from celery_worker.tasks import process_content
        process_content.delay(str(content.id))

    return content


@router.get("/{content_id}/summary", response_model=SummaryResponse)
def get_summary(content_id: str, db: Session = Depends(get_db)):
    """요약 결과를 반환합니다."""
    content = get_content_or_404(db, content_id)
    if content.status == ProcessingStatus.failed:
        raise HTTPException(status_code=500, detail="처리 중 오류가 발생했습니다.")
    if content.status != ProcessingStatus.completed:
        raise HTTPException(status_code=202, detail="아직 처리 중입니다.")
    return SummaryResponse(content_id=content.id, text=content.summary_text or "")


@router.get("/{content_id}/summary/pdf")
def download_summary_pdf(content_id: str, db: Session = Depends(get_db)):
    """요약 PDF를 반환합니다."""
    content = get_content_or_404(db, content_id)
    if not content.summary_text:
        raise HTTPException(status_code=404, detail="요약이 아직 생성되지 않았습니다.")
    pdf_bytes = generate_summary_pdf(content.summary_text)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=summary_{content_id}.pdf"},
    )


@router.get("/{content_id}/questions", response_model=list[QuestionResponse])
def get_questions(content_id: str, db: Session = Depends(get_db)):
    """생성된 문제 목록을 반환합니다."""
    get_content_or_404(db, content_id)
    return db.query(Question).filter(Question.content_id == content_id).all()


@router.get("/{content_id}/questions/pdf")
def download_quiz_pdf(content_id: str, db: Session = Depends(get_db)):
    """문제 PDF를 반환합니다."""
    get_content_or_404(db, content_id)
    questions = db.query(Question).filter(Question.content_id == content_id).all()
    if not questions:
        raise HTTPException(status_code=404, detail="문제가 아직 생성되지 않았습니다.")
    pdf_bytes = generate_quiz_pdf(questions)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=quiz_{content_id}.pdf"},
    )
