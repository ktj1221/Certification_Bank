# 개발 진행 현황

> 최종 업데이트: 2026-03-13

---

## 전체 진행 상태

| 단계 | 내용 | 상태 |
|------|------|------|
| Phase 1 - MVP | 핵심 인프라 및 기능 구현 | ✅ 완료 |
| Phase 2 - 고도화 | PDF 다운로드, AI 추천, 모니터링 | 🔲 예정 |

---

## 구현 완료 항목

### 백엔드 (FastAPI)

#### 프로젝트 구조
```
backend/
├── app/
│   ├── api/
│   │   └── contents.py       # REST API 엔드포인트
│   ├── core/
│   │   └── config.py         # 환경변수 설정 (Settings)
│   ├── models/
│   │   ├── content.py        # Content 모델 (ProcessingStatus enum 포함)
│   │   └── question.py       # Question 모델
│   ├── schemas/
│   │   ├── content.py        # ContentResponse, SummaryResponse
│   │   └── question.py       # QuestionResponse
│   ├── services/
│   │   ├── ai_service.py     # 멀티 프로바이더 AI 서비스
│   │   ├── content_service.py # 파일 저장, DB CRUD
│   │   └── pdf_service.py    # 요약/문제 PDF 생성 (ReportLab)
│   ├── utils/
│   ├── database.py           # SQLAlchemy 세션, Base
│   └── main.py               # FastAPI 앱, CORS, 라우터 등록
├── requirements.txt
└── Dockerfile
```

#### API 엔드포인트 (`/api/v1/contents`)
| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | `/upload` | 파일 업로드 (PDF/TXT/DOC/DOCX, 최대 10MB) |
| GET | `/{id}/summary` | 요약 텍스트 반환 |
| GET | `/{id}/summary/pdf` | 요약 PDF 스트리밍 다운로드 |
| GET | `/{id}/questions` | 생성된 문제 목록 반환 |
| GET | `/{id}/questions/pdf` | 문제 PDF 스트리밍 다운로드 |
| GET | `/health` | 헬스 체크 |
| GET | `/health/ai` | AI 프로바이더 상태 확인 |

#### AI 서비스 (멀티 프로바이더)
`AI_PROVIDER` 환경변수로 프로바이더 선택:

| 프로바이더 | 모델 기본값 | 환경변수 |
|-----------|------------|---------|
| `ollama` | `llama3.1:8b` | `OLLAMA_BASE_URL`, `OLLAMA_MODEL` |
| `gemini` | `gemini-1.5-flash` | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| `openai` | `gpt-4o-mini` | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| `claude` | `claude-haiku-4-5-20251001` | `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` |

- 공통 프롬프트: 자격증 강사 역할 기반 요약 / 4지선다형 문제 생성 (JSON 출력)
- `_parse_questions()`: LLM 응답에서 JSON 배열 파싱

#### 처리 모드
- **SYNC_MODE=true**: Celery 없이 업로드 요청 즉시 동기 처리 (개발/테스트용)
- **SYNC_MODE=false** (기본): Celery 큐에 등록하여 비동기 처리

---

### Celery Worker

```
celery_worker/
├── tasks.py          # process_content 태스크 (max_retries=3, countdown=60)
├── celeryconfig.py   # broker/backend URL 설정
├── utils/
│   ├── parser.py     # 파일 텍스트 추출 (PDF/TXT/DOC)
│   └── generator.py  # AI 요약/문제 생성 호출
└── Dockerfile
```

- `process_content` 태스크: 파일 파싱 → 요약 생성 → 문제 생성 → DB 저장
- 실패 시 60초 후 재시도 (최대 3회)
- `ProcessingStatus`: `pending` → `processing` → `completed` / `failed`

---

### 프론트엔드 (Vue3)

#### 프로젝트 구조
```
frontend/src/
├── views/
│   ├── HomeView.vue      # 홈 (업로드 안내)
│   ├── UploadView.vue    # 파일 업로드 페이지
│   ├── SummaryView.vue   # 요약 결과 페이지
│   └── QuizView.vue      # 문제 풀기 페이지
├── api/
│   └── content.js        # API 호출 함수 (axios)
├── store/
│   └── index.js          # Pinia 스토어 (currentContent)
├── router/
│   └── index.js          # Vue Router 설정
├── components/
│   └── HelloWorld.vue
├── App.vue
└── main.js
```

#### 페이지별 기능
| 페이지 | 경로 | 주요 기능 |
|--------|------|----------|
| Home | `/` | 서비스 소개, 업로드 안내 |
| Upload | `/upload` | 드래그&드롭 + 클릭 파일 선택, 업로드 후 요약 페이지 이동 |
| Summary | `/summary/:id` | 요약 텍스트 표시, PDF 다운로드, 문제 풀기 이동 |
| Quiz | `/quiz/:id` | 4지선다 문제 표시, 즉시 정답/오답 피드백, PDF 다운로드 |

---

### 인프라

#### Docker Compose (개발 환경)
| 서비스 | 이미지 | 포트 |
|--------|--------|------|
| db | postgres:16-alpine | 5432 |
| redis | redis:7-alpine | 6379 |
| ollama | ollama/ollama:latest | 11434 (profile: ollama) |
| backend | ./backend | 8000 |
| celery_worker | ./celery_worker | - |
| frontend | ./frontend | 5173 |

- Ollama는 `--profile ollama` 플래그로만 실행 (선택적)
- `ollama-init` 컨테이너: 기동 후 `llama3.1:8b` 모델 자동 pull

#### Kubernetes (폐쇄망 배포)
```
k8s/
├── deployment.yaml   # Frontend, Backend, Celery Worker Deployment
├── service.yaml      # ClusterIP / NodePort 서비스
└── ingress.yaml      # 외부 트래픽 라우팅
```

---

### 환경변수 설정 (`.env`)
`.env.example`을 `.env`로 복사 후 값 입력:

```env
# DB / 인프라
DATABASE_URL=postgresql://user:password@localhost:5432/certdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=...
UPLOAD_DIR=/tmp/uploads
MAX_UPLOAD_SIZE_MB=10

# AI 프로바이더 선택 (ollama | gemini | openai | claude)
AI_PROVIDER=gemini

# 동기 처리 모드 (개발용)
SYNC_MODE=true

# 각 프로바이더 API 키 / 모델명
GEMINI_API_KEY=...
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
```

---

## 미구현 / 향후 과제

| 항목 | 우선순위 | 비고 |
|------|---------|------|
| 사용자 인증 (로그인/회원가입) | 중 | Phase 2 |
| AI 기반 문제 추천 | 중 | 학습 패턴 분석 |
| 오답 해설 상세화 | 중 | 현재 `explanation` 필드는 있으나 UI 미표시 |
| 처리 상태 폴링 (SYNC_MODE=false 시) | 높음 | 비동기 모드에서 완료 알림 필요 |
| 모니터링 (Prometheus & Grafana) | 낮음 | Phase 2 |
| ELK 스택 로깅 | 낮음 | Phase 2 |
| 테스트 코드 | 중 | 단위/통합 테스트 부재 |
