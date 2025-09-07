import json, hashlib
import azure.functions as func
import azure.durable_functions as df

ORCH_NAME = "orchestrator_function"  # must match the orchestrator folder name

def _instance_id(ctx: dict) -> str:
    # Make instance deterministic per pipeline/run; tweak as you like
    key = f"{ctx.get('factory_name')}|{ctx.get('pipeline_name')}|{ctx.get('run_id') or ''}"
    return hashlib.sha1(key.encode()).hexdigest()

async def main(req: func.HttpRequest, starter: str) -> func.HttpResponse:
    client = df.DurableOrchestrationClient(starter)
    body = req.get_json()
    ctx  = (body or {}).get("context", {})
    iid  = _instance_id(ctx)

    # Try to start; if it already exists, just fall through and return status URLs
    try:
        await client.start_new(ORCH_NAME, instance_id=iid, input_=body)
    except Exception as ex:
        # Durable returns 409 when the instance already exists; ignore that.
        # If you prefer to be strict, inspect the exception message/status here.
        pass

    # Always return the status response for this instance ID
    return client.create_check_status_response(req, iid)
