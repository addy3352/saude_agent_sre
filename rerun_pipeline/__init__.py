import os
from azure.identity import DefaultAzureCredential
from azure.mgmt.datafactory import DataFactoryManagementClient


_cred = DefaultAzureCredential()
SUB = os.getenv("SUBSCRIPTION_ID")
RG = os.getenv("RESOURCE_GROUP")
ADF = os.getenv("DATAFACTORY_NAME")


# You can also use data["pipeline_name"] and override ADF if needed


async def main(data: dict) -> dict:
    pipeline_name = data.get("pipeline_name") or "<pipeline>"
    params = data.get("parameters") or {}
    client = DataFactoryManagementClient(_cred, SUB)
    run_resp = client.pipelines.create_run(resource_group_name=RG, factory_name=ADF, pipeline_name=pipeline_name, parameters=params)
    return {"status": "started", "newRunId": run_resp.run_id}