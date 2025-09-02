# 프롬프트 작성 챗봇

간단한 요구사항을 입력하면 필요한 정보를 수집하여 최적화된 프롬프트를 생성해주는 챗봇 서비스입니다.

## 주요 기능

1. **요구사항 분석**: 사용자의 간단한 요구사항을 분석하여 작업 유형을 파악합니다.
2. **정보 수집**: 프롬프트 최적화에 필요한 정보를 체계적으로 수집합니다.
3. **맞춤형 질문**: 작업 유형에 따라 적절한 후속 질문을 생성합니다.
4. **프롬프트 생성**: 수집된 정보를 바탕으로 최적화된 프롬프트를 생성합니다.

## 설치 및 실행

### 환경 설정

#### 방법 1: UV 사용 (권장)

1. UV 설치 (아직 설치되지 않은 경우)
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

2. 의존성 설치 및 가상환경 생성
```bash
uv sync
```

3. 개발 의존성 포함 설치 (선택사항)
```bash
uv sync --extra dev
```

4. 환경변수 설정
`.env` 파일에 Google API 키를 설정해주세요:
```
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

5. 실행
```bash
uv run streamlit run app.py
```

#### 방법 2: 기존 pip 사용

1. 가상환경 생성 (Python 3.9 이상 필요)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

2. 의존성 설치
```bash
pip install -r requirements.txt
```

3. 환경변수 설정
`.env` 파일에 Google API 키를 설정해주세요:
```
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

4. 실행
```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501`로 접속하면 챗봇을 사용할 수 있습니다.

## 사용 예시

1. **초기 요구사항 입력**: "블로그 글을 쓰고 싶어요"
2. **후속 질문 응답**: 
   - 주제는 무엇인가요?
   - 대상 독자는 누구인가요?
   - 글의 톤앤매너는 어떤 스타일인가요?
3. **최종 프롬프트 생성**: 수집된 정보를 바탕으로 최적화된 프롬프트가 생성됩니다.

## 기술 스택

- **Frontend**: Streamlit
- **AI Model**: Google Gemini API
- **Package Management**: UV (또는 pip)
- **Environment Management**: UV/Python venv
- **Language**: Python 3.9+

## 프로젝트 구조

```
prompt_chatbot/
├── app.py              # 메인 애플리케이션
├── llm_service.py      # LLM 서비스 로직
├── requirements.txt    # pip 의존성 목록
├── pyproject.toml      # UV 프로젝트 설정
├── uv.lock            # UV 의존성 잠금 파일
├── .env               # 환경변수 (API 키)
├── README.md          # 프로젝트 설명
└── test_gemini.py     # API 테스트 스크립트
```

## 주요 클래스

### PromptChatbot
- `analyze_initial_request()`: 초기 요구사항 분석
- `generate_follow_up_questions()`: 후속 질문 생성
- `update_context()`: 대화 컨텍스트 업데이트
- `is_information_sufficient()`: 정보 충분성 판단
- `generate_final_prompt()`: 최종 프롬프트 생성

## 라이선스

MIT License
