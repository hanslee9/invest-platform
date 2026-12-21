"""Claude(Anthropic API) 호출. Secrets의 ANTHROPIC_API_KEY가 있을 때만 씀. 키 값은 화면·기록에 내보내지 않음.
모델: claude-opus-5-5, 사고(thinking)는 자동(adaptive), 거절(refusal)되면 서버가 다른 모델로 이어 받음(fallbacks)."""
from core.secrets import scrub, secret

MODEL = "claude-opus-5-5"
_BETAS = ["server-side-fallback-2026-07-01"]
WEB_SEARCH = {"type": "web_search_20260318", "name": "web_search", "max_uses": 3}


def available():
    return bool(secret("ANTHROPIC_API_KEY"))


def _client():
    import anthropic
    return anthropic.Anthropic(api_key=secret("ANTHROPIC_API_KEY"))


def ask(messages, system, effort="medium", web=False, max_tokens=16000):
    """(답 글, 오류 글) 돌려줌. 둘 중 하나는 None. 웹 검색이 길어지면(pause_turn) 두 번까지 이어 받음."""
    import anthropic
    if not available():
        return None, "ANTHROPIC_API_KEY가 Secrets에 없습니다."
    client = _client()
    msgs = list(messages)
    kw = dict(model=MODEL, max_tokens=max_tokens, system=system, thinking={"type": "adaptive"},
              output_config={"effort": effort}, betas=_BETAS, fallbacks="default")
    if web:
        kw["tools"] = [WEB_SEARCH]
    try:
        for _ in range(3):
            resp = client.beta.messages.create(messages=msgs, **kw)
            if resp.stop_reason == "pause_turn":
                msgs = msgs + [{"role": "assistant", "content": resp.content}]
                continue
            break
    except anthropic.AuthenticationError:
        return None, "API 키가 맞지 않습니다. Secrets의 ANTHROPIC_API_KEY를 확인해 주세요."
    except anthropic.PermissionDeniedError:
        return None, "이 API 키로는 이 모델을 쓸 수 없습니다."
    except anthropic.RateLimitError:
        return None, "잠시 요청이 많습니다. 조금 뒤 다시 해 주세요."
    except anthropic.APIStatusError as e:
        return None, f"API 오류 (HTTP {e.status_code}): {scrub(getattr(e, 'message', e))[:150]}"
    except anthropic.APIConnectionError:
        return None, "Anthropic API에 연결하지 못했습니다."
    if resp.stop_reason == "refusal":
        return None, "이 질문에는 답할 수 없다는 응답이 왔습니다. 다르게 물어봐 주세요."
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
    if resp.stop_reason == "max_tokens":
        text += "\n\n(답이 길어 중간에서 끊겼습니다.)"
    return (text or None), (None if text else "빈 답이 왔습니다.")
