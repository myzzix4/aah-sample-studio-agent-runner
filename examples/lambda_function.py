"""AWS Lambda — EventBridge schedule로 일 1회 Agent 호출.

deployment:
  - IAM role 에 bedrock-agentcore:InvokeAgentRuntime + 환경변수 AGENT_RUNTIME_ARN 박음
  - EventBridge rule: cron(0 9 * * ? *) 같이 일정 시각

예시: 매일 09:00 시장 동향 요약 → Slack 발송
"""
import json
import os

from client.runtime import AgentRuntimeClient


def lambda_handler(event, context):
    prompt = event.get("prompt") or os.environ.get("DEFAULT_PROMPT", "오늘 시장 동향 요약")
    c = AgentRuntimeClient()
    r = c.invoke(prompt, session_id=f"lambda-{context.aws_request_id}")
    output = r.get("output") or r.get("answer") or ""

    # Slack post (선택)
    slack_url = os.environ.get("SLACK_WEBHOOK_URL")
    if slack_url and output:
        import urllib.request as ur
        ur.urlopen(ur.Request(
            slack_url,
            data=json.dumps({"text": output}).encode(),
            headers={"Content-Type": "application/json"}, method="POST"
        )).read()

    return {"statusCode": 200, "body": output[:500]}
