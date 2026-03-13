from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/certdb"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "change-this-secret-key"
    UPLOAD_DIR: str = "/tmp/uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # 로컬 테스트용 (Docker 없이)
    SYNC_MODE: bool = False          # True → Celery 없이 업로드 즉시 처리

    # AI 공통 설정
    AI_PROVIDER: str = "ollama"        # ollama | gemini | openai | claude
    AI_TIMEOUT_SECONDS: int = 120
    MAX_TEXT_FOR_AI: int = 6000
    QUESTIONS_PER_CONTENT: int = 10

    # Ollama (폐쇄망 기본)
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    OLLAMA_MODEL: str = "llama3.1:8b"

    # Google Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Anthropic Claude
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-haiku-4-5-20251001"

    class Config:
        env_file = (".env", "../.env")   # backend/ 또는 루트에서 실행 모두 지원


settings = Settings()
