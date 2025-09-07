import os, json
from azure.identity import DefaultAzureCredential
from azure.data.tables import TableServiceClient


ACCOUNT_URL = os.getenv("STORAGE_ACCOUNT_URL")
TABLE_DECISIONS = os.getenv("TABLE_DECISIONS", "AgentDecisions")


_cred = DefaultAzureCredential()
_svc = TableServiceClient(account_url=ACCOUNT_URL, credential=_cred)
_tbl = _svc.get_table_client(TABLE_DECISIONS)


async def main(data: dict) -> str:
# Expect fields: action, attempt, agent, category, and identifiers
 pk = data.get("pipeline_name", "sre")
 row = {
 "PartitionKey": pk,
 "RowKey": data.get("run_id", "unknown"),
 "payload": json.dumps(data)[:32000] 
}
 _tbl.upsert_entity(row)
 return "ok"