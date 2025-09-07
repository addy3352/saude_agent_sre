import os, json, requests


WEBHOOK = os.getenv("TEAMS_WEBHOOK_URL")


async def main(data: dict) -> str:
    if not WEBHOOK:
        return "noop"
    text = f"[SAUDE] {data.get('reason','event')} for pipeline {data.get('pipeline_name','<unknown>')} (run {data.get('run_id','?')})"
    try:
        requests.post(WEBHOOK, json={"text": text}, timeout=10)
    except Exception:
        pass
    return "sent"