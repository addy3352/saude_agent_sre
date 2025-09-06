import os
from azure.identity import DefaultAzureCredential
from azure.monitor.query import LogsQueryClient, LogsQueryStatus


WORKSPACE_ID = os.getenv("LOG_ANALYTICS_WORKSPACE_ID")
_cred = DefaultAzureCredential()
_lq = LogsQueryClient(_cred)


KQL = """
ADFActivityRun
| where TimeGenerated > ago(24h) and Status == "Failed"
| where isnotempty(Error)
| project TimeGenerated, PipelineName, ActivityName, Error = tostring(Error)
| top 1 by TimeGenerated desc
"""


# Very simple heuristic (you can push the error string through AOAI for a smarter category)


def _categorize(err: str) -> dict:
e = (err or "").lower()
if any(x in e for x in ["blobnotfound", "no such file", "does not exist", "pathnotfound", "could not find file", "404"]):
return {"category": "filenotfound", "retryable": True}
if any(x in e for x in ["429", "throttle", "too many requests", "gatewaytimeout", "503", "502", "connection reset", "timeout"]):
return {"category": "transient", "retryable": True}
if any(x in e for x in ["aadsts", "unauthorized", "forbidden", "401", "403"]):
return {"category": "auth", "retryable": False}
if any(x in e for x in ["dns", "enotfound", "host"]):
return {"category": "network", "retryable": True}
if any(x in e for x in ["schema", "parse", "mapping", "null value"]):
return {"category": "data", "retryable": False}
return {"category": "other", "retryable": False}


async def main(data: dict) -> dict:
try:
resp = _lq.query_workspace(workspace_id=WORKSPACE_ID, query=KQL, timespan=None)
if resp.status == LogsQueryStatus.SUCCESS and resp.tables:
row = resp.tables[0].rows[0]
err = row[3]
return _categorize(err)
except Exception:
pass
return {"category": "other", "retryable": False}
```