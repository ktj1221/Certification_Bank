import os
import uuid
import logging
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.models.content import Content, ProcessingStatus
from app.core.config import settings

logger = logging.getLogger(__name__)


def save_uploaded_file(file: UploadFile) -> str:
    """업로드된 파일을 로컬에 저장하고 경로를 반환합니다."""
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    return file_path


def create_content(db: Session, file: UploadFile) -> Content:
    """파일을 저장하고 Content 레코드를 생성합니다."""
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content_bytes = file.file.read()
    if len(content_bytes) > max_size:
        raise HTTPException(status_code=413, detail="파일 크기가 제한을 초과했습니다.")
    file.file.seek(0)

    try:
        file_path = save_uploaded_file(file)
    except Exception as e:
        logger.error(f"파일 저장 실패: {e}")
        raise HTTPException(status_code=500, detail="파일 저장에 실패했습니다.")

    content = Content(
        original_filename=file.filename,
        file_path=file_path,
        status=ProcessingStatus.pending,
    )
    db.add(content)
    db.commit()
    db.refresh(content)
    return content


def get_content_or_404(db: Session, content_id: str) -> Content:
    """Content를 조회하고 없으면 404를 반환합니다."""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="콘텐츠를 찾을 수 없습니다.")
    return content
