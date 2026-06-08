"""LangChain LLM subclass — 기존 chain 에 Studio Agent 끼워넣기.

사용:
    from examples.langchain_wrapper import AgentCoreLLM
    llm = AgentCoreLLM(runtime_arn="arn:aws:bedrock-agentcore:...")
    chain = prompt_template | llm
    result = chain.invoke({"question": "약관 검색"})
"""
from typing import Any, List, Optional

try:
    from langchain_core.language_models.llms import LLM
except ImportError:
    LLM = object  # type: ignore

from client.runtime import AgentRuntimeClient


class AgentCoreLLM(LLM):
    runtime_arn: str = ""
    region: str = "us-east-1"
    session_id: Optional[str] = None
    _client: Optional[AgentRuntimeClient] = None

    @property
    def _llm_type(self) -> str:
        return "aah-agentcore"

    def _call(self, prompt: str, stop: Optional[List[str]] = None,
                **kwargs: Any) -> str:
        if self._client is None:
            self._client = AgentRuntimeClient(runtime_arn=self.runtime_arn,
                                                 region=self.region)
        r = self._client.invoke(prompt, session_id=self.session_id)
        return r.get("output") or r.get("answer") or ""
