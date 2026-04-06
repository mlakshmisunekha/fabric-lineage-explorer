"""
fabric_client.py
Thin wrapper around the Microsoft Fabric REST API.
Handles auth via MSAL and paginates list endpoints automatically.
"""

import logging
import os
from typing import Any

import msal
import requests

logger = logging.getLogger(__name__)

FABRIC_API_BASE = os.environ.get("FABRIC_API_BASE", "https://api.fabric.microsoft.com/v1")
FABRIC_SCOPE = ["https://api.fabric.microsoft.com/.default"]

ARTIFACT_TYPES = [
    "lakehouses", "dataflows", "pipelines", "notebooks",
    "datasets", "reports", "warehouses", "mlModels",
]


class FabricClient:
    """Authenticated client for the Microsoft Fabric REST API."""

    def __init__(self):
        self._token: str | None = None
        self._app = msal.ConfidentialClientApplication(
            client_id=os.environ["AZURE_CLIENT_ID"],
            client_credential=os.environ["AZURE_CLIENT_SECRET"],
            authority=f"https://login.microsoftonline.com/{os.environ['AZURE_TENANT_ID']}",
        )

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    def _get_token(self) -> str:
        if self._token:
            return self._token
        result = self._app.acquire_token_for_client(scopes=FABRIC_SCOPE)
        if "access_token" not in result:
            raise RuntimeError(f"MSAL auth failed: {result.get('error_description')}")
        self._token = result["access_token"]
        return self._token

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._get_token()}", "Content-Type": "application/json"}

    def _get(self, path: str) -> Any:
        url = f"{FABRIC_API_BASE}{path}"
        items, continuation = [], None

        while True:
            params = {"continuationToken": continuation} if continuation else {}
            resp = requests.get(url, headers=self._headers(), params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()

            # Handle paginated list responses
            if isinstance(data, dict) and "value" in data:
                items.extend(data["value"])
                continuation = data.get("continuationToken")
                if not continuation:
                    break
            else:
                return data  # Single-object response

        return items

    # ------------------------------------------------------------------
    # Workspace APIs
    # ------------------------------------------------------------------

    def list_workspaces(self) -> list[dict]:
        return self._get("/workspaces")

    def get_workspace(self, workspace_id: str) -> dict:
        return self._get(f"/workspaces/{workspace_id}")

    # ------------------------------------------------------------------
    # Artifact APIs
    # ------------------------------------------------------------------

    def list_artifacts(self, workspace_id: str) -> dict[str, list[dict]]:
        """Fetch all artifact types for a workspace. Returns dict keyed by type."""
        result = {}
        for artifact_type in ARTIFACT_TYPES:
            try:
                items = self._get(f"/workspaces/{workspace_id}/{artifact_type}")
                result[artifact_type] = items
                logger.debug("Fetched %d %s from workspace %s", len(items), artifact_type, workspace_id)
            except requests.HTTPError as exc:
                if exc.response.status_code == 404:
                    result[artifact_type] = []  # Type not available in this workspace
                else:
                    logger.warning("Failed to fetch %s: %s", artifact_type, exc)
                    result[artifact_type] = []
        return result

    def get_artifact_lineage(self, workspace_id: str, artifact_id: str) -> dict:
        """Fetch upstream/downstream lineage for a specific artifact."""
        try:
            return self._get(f"/workspaces/{workspace_id}/items/{artifact_id}/lineage")
        except requests.HTTPError:
            return {"upstreamArtifacts": [], "downstreamArtifacts": []}
