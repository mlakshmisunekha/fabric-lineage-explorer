"""
main.py
FastAPI backend for Fabric Lineage Explorer.
"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from fabric_client import FabricClient
from lineage_builder import LineageBuilder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Fabric Lineage Explorer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = FabricClient()


@app.get("/api/workspaces")
async def list_workspaces():
    try:
        return client.list_workspaces()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/lineage/{workspace_id}")
async def get_lineage(workspace_id: str):
    try:
        artifacts = client.list_artifacts(workspace_id)
        builder = LineageBuilder(workspace_id)
        builder.add_artifacts(artifacts)

        # Fetch lineage for each artifact
        all_ids = [
            item.get("id") or item.get("objectId", "")
            for items in artifacts.values()
            for item in items
        ]
        lineage_responses = {}
        for artifact_id in all_ids:
            if artifact_id:
                lineage_responses[artifact_id] = client.get_artifact_lineage(workspace_id, artifact_id)

        builder.add_lineage_edges(lineage_responses)
        graph = builder.build()
        return graph.to_dict()
    except Exception as exc:
        logger.exception("Failed to build lineage graph")
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/artifact/{workspace_id}/{artifact_id}")
async def get_artifact(workspace_id: str, artifact_id: str):
    try:
        lineage = client.get_artifact_lineage(workspace_id, artifact_id)
        return lineage
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
