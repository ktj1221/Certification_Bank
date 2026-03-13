import logging
import re
import sys
import os
from typing import List, Dict

logger = logging.getLogger(__name__)

MAX_TEXT_LENGTH = 8000


def generate_summary(text: str) -> str:
    """AI를 사용해 요약을 생성합니다. AI 불가 시 규칙 기반으로 대체합니다."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../backend"))
        from app.services.ai_service import ai_service
        return ai_service.generate_summary(text)
    except Exception as e:
        logger.warning(f"AI 요약 생성 실패, 규칙 기반으로 대체합니다: {e}")
        return _fallback_summary(text)


def generate_questions(text: str) -> List[Dict]:
    """AI를 사용해 문제를 생성합니다. AI 불가 시 규칙 기반으로 대체합니다."""
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../backend"))
        from app.services.ai_service import ai_service
        from app.core.config import settings
        questions = ai_service.generate_questions(text, count=settings.QUESTIONS_PER_CONTENT)
        if questions:
            return questions
        logger.warning("AI가 빈 문제 목록을 반환했습니다. 규칙 기반으로 대체합니다.")
        return _fallback_questions(text)
    except Exception as e:
        logger.warning(f"AI 문제 생성 실패, 규칙 기반으로 대체합니다: {e}")
        return _fallback_questions(text)


def _fallback_summary(text: str) -> str:
    """규칙 기반 추출 요약 (AI 대체용)."""
    truncated = text[:MAX_TEXT_LENGTH]
    sentences = re.split(r"(?<=[.!?])\s+", truncated)
    summary_sentences = sentences[:min(10, len(sentences))]
    return " ".join(summary_sentences)


def _fallback_questions(text: str) -> List[Dict]:
    """규칙 기반 문제 생성 (AI 대체용)."""
    truncated = text[:MAX_TEXT_LENGTH]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", truncated) if len(s.strip()) > 20]
    questions = []

    for i, sentence in enumerate(sentences[:10]):
        words = sentence.split()
        if len(words) < 5:
            continue
        keyword_idx = len(words) // 2
        keyword = words[keyword_idx]
        blanked = words.copy()
        blanked[keyword_idx] = "___"
        questions.append({
            "question": f"다음 빈칸에 들어갈 알맞은 단어를 고르시오: '{' '.join(blanked)}'",
            "choices": [keyword, f"오답A_{i}", f"오답B_{i}", f"오답C_{i}"],
            "answer": 0,
            "explanation": f"정답: {keyword} — 원문: {sentence}",
        })

    return questions
