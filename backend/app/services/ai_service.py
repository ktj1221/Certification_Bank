"""
멀티 프로바이더 AI 서비스

AI_PROVIDER 환경변수로 프로바이더를 선택합니다:
  - ollama  : 폐쇄망 로컬 LLM (기본값)
  - gemini  : Google Gemini API (무료 티어 제공)
  - openai  : OpenAI API
  - claude  : Anthropic Claude API
"""

import json
import logging
from abc import ABC, abstractmethod
from typing import List, Dict

from app.core.config import settings

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# 공통 프롬프트
# ──────────────────────────────────────────────

SUMMARY_PROMPT = """당신은 자격증 시험 전문 강사입니다.
아래 텍스트를 읽고 자격증 시험에 자주 출제되는 핵심 내용을 중심으로 요약해주세요.

요약 규칙:
- 핵심 개념, 정의, 공식, 절차를 중심으로 작성
- 시험에 중요한 내용에는 ★ 표시
- 불릿 포인트(•) 형식으로 읽기 쉽게 구성
- 한국어로 작성

텍스트:
{text}

요약:"""

QUESTION_PROMPT = """당신은 자격증 시험 출제 전문가입니다.
아래 텍스트를 읽고 자격증 시험에 출제될 수 있는 4지선다형 문제를 {count}개 생성해주세요.

규칙:
- 핵심 개념, 정의, 절차에 대한 문제 출제
- 오답도 그럴듯하게 작성 (단순 무의미한 오답 금지)
- 반드시 아래 JSON 형식으로만 응답 (다른 텍스트 없이)

텍스트:
{text}

응답 형식 (JSON 배열):
[
  {{
    "question": "문제 내용",
    "choices": ["선택지1", "선택지2", "선택지3", "선택지4"],
    "answer": 0,
    "explanation": "정답 해설"
  }}
]"""


# ──────────────────────────────────────────────
# 추상 베이스
# ──────────────────────────────────────────────

class BaseAIProvider(ABC):
    @abstractmethod
    def generate_summary(self, text: str) -> str: ...

    @abstractmethod
    def generate_questions(self, text: str, count: int) -> List[Dict]: ...

    @abstractmethod
    def is_available(self) -> bool: ...

    def _parse_questions(self, raw: str) -> List[Dict]:
        """LLM 응답에서 JSON 배열을 파싱합니다."""
        try:
            start = raw.find("[")
            end = raw.rfind("]") + 1
            if start == -1 or end == 0:
                raise ValueError("JSON 배열을 찾을 수 없습니다.")
            return json.loads(raw[start:end])
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"문제 파싱 실패: {e}\n원본:\n{raw[:500]}")
            return []


# ──────────────────────────────────────────────
# Ollama 프로바이더 (폐쇄망 기본)
# ──────────────────────────────────────────────

class OllamaProvider(BaseAIProvider):
    def __init__(self):
        import httpx
        self._httpx = httpx
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.AI_TIMEOUT_SECONDS

    def _generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 4096},
        }
        with self._httpx.Client(timeout=self.timeout) as client:
            response = client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json()["response"]

    def generate_summary(self, text: str) -> str:
        return self._generate(SUMMARY_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI]))

    def generate_questions(self, text: str, count: int) -> List[Dict]:
        raw = self._generate(QUESTION_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI], count=count))
        return self._parse_questions(raw)

    def is_available(self) -> bool:
        try:
            import httpx
            with httpx.Client(timeout=5) as client:
                return client.get(f"{self.base_url}/api/tags").status_code == 200
        except Exception:
            return False


# ──────────────────────────────────────────────
# Google Gemini 프로바이더
# ──────────────────────────────────────────────

class GeminiProvider(BaseAIProvider):
    def __init__(self):
        from google import genai
        from google.genai import types
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model_name = settings.GEMINI_MODEL
        self.config = types.GenerateContentConfig(
            temperature=0.3,
            max_output_tokens=4096,
        )

    def _generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=self.config,
        )
        return response.text

    def generate_summary(self, text: str) -> str:
        return self._generate(SUMMARY_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI]))

    def generate_questions(self, text: str, count: int) -> List[Dict]:
        raw = self._generate(QUESTION_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI], count=count))
        return self._parse_questions(raw)

    def is_available(self) -> bool:
        return bool(settings.GEMINI_API_KEY)


# ──────────────────────────────────────────────
# OpenAI 프로바이더
# ──────────────────────────────────────────────

class OpenAIProvider(BaseAIProvider):
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def _generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=4096,
        )
        return response.choices[0].message.content

    def generate_summary(self, text: str) -> str:
        return self._generate(SUMMARY_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI]))

    def generate_questions(self, text: str, count: int) -> List[Dict]:
        raw = self._generate(QUESTION_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI], count=count))
        return self._parse_questions(raw)

    def is_available(self) -> bool:
        return bool(settings.OPENAI_API_KEY)


# ──────────────────────────────────────────────
# Anthropic Claude 프로바이더
# ──────────────────────────────────────────────

class ClaudeProvider(BaseAIProvider):
    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.CLAUDE_MODEL

    def _generate(self, prompt: str) -> str:
        message = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    def generate_summary(self, text: str) -> str:
        return self._generate(SUMMARY_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI]))

    def generate_questions(self, text: str, count: int) -> List[Dict]:
        raw = self._generate(QUESTION_PROMPT.format(text=text[:settings.MAX_TEXT_FOR_AI], count=count))
        return self._parse_questions(raw)

    def is_available(self) -> bool:
        return bool(settings.ANTHROPIC_API_KEY)


# ──────────────────────────────────────────────
# 팩토리 & 싱글톤
# ──────────────────────────────────────────────

_PROVIDERS = {
    "ollama": OllamaProvider,
    "gemini": GeminiProvider,
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
}


def _create_provider() -> BaseAIProvider:
    provider_name = settings.AI_PROVIDER.lower()
    cls = _PROVIDERS.get(provider_name)
    if cls is None:
        raise ValueError(f"지원하지 않는 AI_PROVIDER: '{provider_name}'. 가능한 값: {list(_PROVIDERS)}")
    logger.info(f"AI 프로바이더 초기화: {provider_name}")
    return cls()


ai_service: BaseAIProvider = _create_provider()
