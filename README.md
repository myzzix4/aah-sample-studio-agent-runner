# Sample #5 — Studio Agent Runner (Client Library)

| 차원 | 선택 |
|---|---|
| **UI** | ❌ 없음 |
| **Agent** | ✅ AAH Agent Studio 산출물 (외부 시스템에서 호출) |

Studio 에서 만든 Agent의 baked ARN을 **외부 시스템** (Lambda / cron / Slack bot / 다른 백엔드) 에서
호출하는 client 라이브러리 및 예제 모음.

배포 대상이 아닌 **레시피 repo** — 개발자가 자기 프로젝트에 코드 그대로 복사해서 사용.

## 디렉토리

- `client/` — boto3 wrapper (Python). retry/backoff/SSE streaming 핸들링.
- `examples/`
  - `lambda_function.py` — AWS Lambda 에서 EventBridge schedule 로 일 1회 호출
  - `cli.py` — 터미널 CLI (질의 입력 → 응답 출력)
  - `slack_bot.py` — Slack `/ask` 슬래시 명령어 핸들러
  - `langchain_wrapper.py` — LangChain LLM subclass (기존 chain 에 끼워넣음)

## 빠른 시작

\`\`\`bash
# 1) Studio 에서 만든 Agent ARN 받기 (/agents 페이지)
export AGENT_RUNTIME_ARN="arn:aws:bedrock-agentcore:..."

# 2) CLI 예제
pip install boto3
python examples/cli.py "약관 검색해줘"
\`\`\`

## 매니페스트 없음

이 repo 는 AAH Code Deploy 의 자체 배포 대상이 아닙니다 — Studio 결과물을 **외부에서
사용하는 방법** 을 보여주는 코드 예제 모음입니다.

Code Deploy 페이지의 샘플 #5 카드를 클릭하면 `/agents` 페이지로 이동합니다 (Studio 결과물
배포 시작점).
