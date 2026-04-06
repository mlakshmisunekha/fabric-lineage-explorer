"""
lineage_builder.py
Builds a node/edge graph from Fabric artifact metadata and lineage API responses.
Used to power the D3.js force-directed graph in the frontend.
"""

from dataclasses import dataclass, field, asdict
from typing import Any

# Map Fabric API artifact type → display label + color hint for the frontend
ARTIFACT_META = {
    "lakehouses":  {"label": "Lakehouse",  "color": "#1a5276"},
    "dataflows":   {"label": "Dataflow",   "color": "#117a65"},
    "pipelines":   {"label": "Pipeline",   "color": "#7d6608"},
    "notebooks":   {"label": "Notebook",   "color": "#6c3483"},
    "datasets":    {"label": "Dataset",    "color": "#1a5276"},
    "reports":     {"label": "Report",     "color": "#922b21"},
    "warehouses":  {"label": "Warehouse",  "color": "#0e6655"},
    "mlModels":    {"label": "ML Model",   "color": "#784212"},
}


@dataclass
class Node:
    id: str
    name: str
    type: str
    label: str
    color: str
    workspace_id: str
    metadata: dict = field(default_factory=dict)


@dataclass
class Edge:
    source: str
    target: str
    type: str = "lineage"


@dataclass
class LineageGraph:
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        }


class LineageBuilder:
    """
    Builds a LineageGraph from raw Fabric API artifact data.

    Usage:
        builder = LineageBuilder(workspace_id)
        builder.add_artifacts(artifacts_by_type)
        builder.add_lineage_edges(lineage_responses)
        graph = builder.build()
    """

    def __init__(self, workspace_id: str):
        self.workspace_id = workspace_id
        self._nodes: dict[str, Node] = {}
        self._edges: list[Edge] = []

    def add_artifacts(self, artifacts_by_type: dict[str, list[dict]]) -> None:
        """Register all artifacts as graph nodes."""
        for artifact_type, items in artifacts_by_type.items():
            meta = ARTIFACT_META.get(artifact_type, {"label": artifact_type, "color": "#555"})
            for item in items:
                node_id = item.get("id") or item.get("objectId", "")
                if not node_id:
                    continue
                self._nodes[node_id] = Node(
                    id=node_id,
                    name=item.get("displayName") or item.get("name", "Unnamed"),
                    type=artifact_type,
                    label=meta["label"],
                    color=meta["color"],
                    workspace_id=self.workspace_id,
                    metadata={k: v for k, v in item.items() if k not in ("id", "displayName")},
                )

    def add_lineage_edges(self, lineage_by_artifact: dict[str, dict]) -> None:
        """Add directed edges from lineage API responses."""
        seen = set()
        for artifact_id, lineage in lineage_by_artifact.items():
            for upstream in lineage.get("upstreamArtifacts", []):
                src = upstream.get("artifactId", "")
                if src and artifact_id and (src, artifact_id) not in seen:
                    self._edges.append(Edge(source=src, target=artifact_id))
                    seen.add((src, artifact_id))

            for downstream in lineage.get("downstreamArtifacts", []):
                tgt = downstream.get("artifactId", "")
                if tgt and artifact_id and (artifact_id, tgt) not in seen:
                    self._edges.append(Edge(source=artifact_id, target=tgt))
                    seen.add((artifact_id, tgt))

    def build(self) -> LineageGraph:
        # Only keep edges where both endpoints are known nodes
        valid_ids = set(self._nodes.keys())
        clean_edges = [e for e in self._edges if e.source in valid_ids and e.target in valid_ids]
        return LineageGraph(nodes=list(self._nodes.values()), edges=clean_edges)
