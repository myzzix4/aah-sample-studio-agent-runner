"""Slack /ask 슬래시 명령어 핸들러 — Lambda + API Gateway.

사용자가 `/ask 약관 검색해줘` 하면 Agent 호출 후 응답을 Slack 으로 회신.
"""
import json
import os
import urllib.parse

from client.runtime import AgentRuntimeClient


def handler(event, context):
    # Slack은 form-urlencoded
    body = urllib.parse.parse_qs(event.get("body", ""))
    text = (body.get("text") or [""])[0]
    user = (body.get("user_id") or ["unknown"])[0]
    if not text:
        return {"statusCode": 200, "body": json.dumps({"text": "질의 내용을 입력해주세요"})}

    c = AgentRuntimeClient()
    r = c.invoke(text, session_id=f"slack-{user}")
    output = r.get("output") or "(응답 없음)"

    # in_channel — 사용자 질문 + Agent 응답 같이 보이게
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "response_type": "in_channel",
            "text": f"Q: {text}\n\nA: {output[:2000]}",
        }, ensure_ascii=False),
    }
