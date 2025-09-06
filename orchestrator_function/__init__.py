import azure.durable_functions as df
from datetime import timedelta


# Durable orchestrator: classify -> (file-not-found => 1-3 retries with 300s waits) -> rerun or notify


def orchestrator_function(context: df.DurableOrchestrationContext):
data = context.get_input() or {}
cls = yield context.call_activity("classify_failure", data)


if cls.get("category") == "filenotfound":
for attempt in range(1, 4):
exists = yield context.call_activity("check_path_exists", data)
if exists:
res = yield context.call_activity("rerun_pipeline", data)
yield context.call_activity("log_decision", {
"action": "retry", "attempt": attempt, "agent": "sre", "category": "filenotfound", **data
})
return res
# wait 300 seconds before next attempt
yield context.create_timer(context.current_utc_datetime + timedelta(seconds=300))
yield context.call_activity("notify", {"level": "warn", "reason": "file_not_found", **data})
return {"status": "escalated", "category": "filenotfound"}


if cls.get("retryable"):
res = yield context.call_activity("rerun_pipeline", data)
yield context.call_activity("log_decision", {
"action": "retry", "attempt": 1, "agent": "sre", "category": cls.get("category", "transient"), **data
})
return res


yield context.call_activity("notify", {"level": "info", "reason": "non_retryable", "category": cls.get("category"), **data})
return {"status": "not_retried", "category": cls.get("category", "other")}


main = df.Orchestrator.create(orchestrator_function)