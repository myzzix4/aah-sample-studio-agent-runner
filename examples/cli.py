"""터미널 CLI — Studio Agent 에 질의 + 응답 출력.

사용:
  export AGENT_RUNTIME_ARN="arn:aws:bedrock-agentcore:..."
  python examples/cli.py "약관 검색해줘"
  python examples/cli.py --stream "약관 검색해줘"
"""
import argparse
import sys

from client.runtime import AgentRuntimeClient


def main():
    p = argparse.ArgumentParser()
    p.add_argument("prompt", help="질의 내용")
    p.add_argument("--session", default=None, help="세션 ID (멀티턴)")
    p.add_argument("--stream", action="store_true", help="SSE streaming 사용")
    args = p.parse_args()

    c = AgentRuntimeClient()

    if args.stream:
        print(f"▶ stream invoke: {args.prompt}\n")
        for ev in c.stream(args.prompt, session_id=args.session):
            kind = ev.get("event") or ev.get("kind")
            if kind == "token":
                sys.stdout.write(ev.get("text", ""))
                sys.stdout.flush()
            elif kind == "tool_use_start":
                print(f"\n🔧 {ev.get('name')} 호출…", file=sys.stderr)
            elif kind in ("done", "final"):
                print()
        return

    r = c.invoke(args.prompt, session_id=args.session)
    print(r.get("output") or r.get("answer") or r)


if __name__ == "__main__":
    main()
