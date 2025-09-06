import json
import azure.functions as func
import azure.durable_functions as df


async def main(req: func.HttpRequest, starter: str) -> func.HttpResponse:
    client = df.DurableOrchestrationClient(starter)
    data = req.get_json()
    instance_id = await client.start_new("orchestrator_function", None, data)
    body = json.dumps({"instanceId": instance_id})
    return func.HttpResponse(body=body, status_code=202, mimetype="application/json")