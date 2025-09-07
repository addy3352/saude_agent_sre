import azure.durable_functions as df
from datetime import timedelta


# Durable orchestrator: classify -> (file-not-found => 1-3 retries with 300s waits) -> rerun or notify
def orchestrator_function(context: df.DurableOrchestrationContext):
    event = context.get_input() or {}
    ctx   = event.get("context", {})
    cat   = (ctx.get("category") or "Other").lower()

    # Always enrich once (gets real run_id if missing, last error, etc.)
    ctx = yield context.call_activity("fetch_run_context", ctx)
    data = context.get_input() or {}
    cls = yield context.call_activity("classify_failure", data)

    if cat == "filenotfound":
        # 1–3 waits of 300s; proceed only if path appears
        for _ in range(3):
            exists = yield context.call_activity("check_path_exists", ctx)
            if exists:
                ok = yield context.call_activity("rerun_pipeline", ctx)
                return {"result": "rerun-started" if ok else "rerun-failed", "ctx": ctx}
            yield context.create_timer(context.current_utc_datetime + df.timedelta(seconds=300))
        yield context.call_activity("notify_admin", {**ctx, "reason": "file still missing"})
        return {"result": "notified", "ctx": ctx}

    if cat == "transient":
        # exponential backoff retries
        for wait in (30, 60, 120):
            ok = yield context.call_activity("rerun_pipeline", ctx)
            if ok:
                return {"result": "rerun-started", "ctx": ctx}
            yield context.create_timer(context.current_utc_datetime + df.timedelta(seconds=wait))
        yield context.call_activity("notify_admin", {**ctx, "reason": "retry budget exhausted"})
        return {"result": "notified", "ctx": ctx}

    if cat == "auth":
        yield context.call_activity("notify_admin", {**ctx, "reason": "auth failure"})
        return {"result": "notified", "ctx": ctx}

    # default
    yield context.call_activity("notify_admin", {**ctx, "reason": "uncategorized"})
    return {"result": "notified", "ctx": ctx}
    

main = df.Orchestrator.create(orchestrator_function)
