import logging
import os
from celery import Celery
from sqlalchemy.orm import Session

from celery_worker.celeryconfig import CELERY_BROKER_URL, CELERY_RESULT_BACKEND

logger = logging.getLogger(__name__)

app = Celery("tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)


@app.task(bind=True, max_retries=3)
def process_content(self, content_id: str):
    """업로드된 파일을 파싱하여 요약과 문제를 생성합니다."""
    from app.database import SessionLocal
    from app.models.content import Content, ProcessingStatus
    from app.models.question import Question
    from celery_worker.utils.parser import extract_text
    from celery_worker.utils.generator import generate_summary, generate_questions

    db: Session = SessionLocal()
    try:
        content = db.query(Content).filter(Content.id == content_id).first()
        if not content:
            logger.error(f"Content not found: {content_id}")
            return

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
                choices=q["choices"],
                answer=q["answer"],
                explanation=q.get("explanation"),
            )
            db.add(question)
        db.commit()

        logger.info(f"Content {content_id} 처리 완료")

    except Exception as exc:
        logger.error(f"Content {content_id} 처리 실패: {exc}")
        content = db.query(Content).filter(Content.id == content_id).first()
        if content:
            content.status = ProcessingStatus.failed
            db.commit()
        raise self.retry(exc=exc, countdown=60)
    finally:
        db.close()
