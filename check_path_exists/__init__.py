from urllib.parse import urlparse
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobClient


_cred = DefaultAzureCredential()


# MVP: supports https blob paths. Extend to ADLS (abfss) using DataLake SDK if needed.


def _exists_https_blob(url: str) -> bool:
u = urlparse(url)
# Expecting https://<acct>.blob.core.windows.net/<container>/<path>
bc = BlobClient(account_url=f"{u.scheme}://{u.netloc}", container_name=u.path.split('/')[1], blob_name='/'.join(u.path.split('/')[2:]), credential=_cred)
return bc.exists()


async def main(data: dict) -> bool:
expected = data.get("expected_path")
if not expected:
return False
if expected.startswith("https://"):
return _exists_https_blob(expected)
# TODO: handle abfss:// via azure-storage-file-datalake PathClient
return False