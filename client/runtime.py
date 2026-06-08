"""boto3 wrapper for invoke_agent_runtime — retry + SSE + JSON."""
import json
import logging
import os
import time
from typing import Iterator, Optional

import boto3

log = logging.getLogger(__name__)


class AgentRuntimeClient:
    def __init__(self, runtime_arn: Optional[str] = None, region: str = "us-east-1"):
        self.runtime_arn = runtime_arn or os.environ["AGENT_RUNTIME_ARN"]
        self.region = region
        self._client = boto3.client("bedrock-agentcore", region_name=region)

    def invoke(self, prompt: str, session_id: Optional[str] = None,
                  timeout: int = 60, retries: int = 2) -> dict:
        """Buffered invoke — 응답 한방에 받음."""
        payload = json.dumps({"input": prompt, "session_id": session_id or "default"},
                              ensure_ascii=False).encode("utf-8")
        last_err = None
        for attempt in range(retries + 1):
            try:
                r = self._client.invoke_agent_runtime(
                    agentRuntimeArn=self.runtime_arn, payload=payload,
                    contentType="application/json", accept="application/json",
                    runtimeSessionId=session_id or "default",
                )
                raw = r["response"].read().decode("utf-8", errors="replace")
                try: return json.loads(raw)
                except Exception: return {"output": raw}
            except Exception as e:
                last_err = e
                if attempt < retries:
                    time.sleep(2 ** attempt)
                    continue
                raise

    def stream(self, prompt: str, session_id: Optional[str] = None) -> Iterator[dict]:
        """SSE stream — yields token / tool_use / done 이벤트."""
        payload = json.dumps({"input": prompt, "session_id": session_id or "default"},
                              ensure_ascii=False).encode("utf-8")
        r = self._client.invoke_agent_runtime(
            agentRuntimeArn=self.runtime_arn, payload=payload,
            contentType="application/json", accept="text/event-stream",
            runtimeSessionId=session_id or "default",
        )
        buf = b""
        for chunk in iter(lambda: r["response"].read(2048), b""):
            buf += chunk
            while b"\n\n" in buf:
                blk, buf = buf.split(b"\n\n", 1)
                lines = blk.decode().split("\n")
                ev = next((l[6:].strip() for l in lines if l.startswith("event:")), "message")
                data = "\n".join(l[5:].strip() for l in lines if l.startswith("data:"))
                if data:
                    try: yield {"event": ev, **json.loads(data)}
                    except Exception: yield {"event": ev, "raw": data}
