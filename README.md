# Fabric Lineage Explorer

An interactive data lineage visualizer for Microsoft Fabric workspaces. Connects to the Fabric REST API, pulls artifact dependency metadata, and renders a live, navigable graph showing how datasets, dataflows, pipelines, and reports connect.

> **Why this exists:** Microsoft Fabric's built-in lineage view is read-only and hard to navigate at scale. This tool lets data engineers explore, filter, and export lineage graphs for impact analysis and documentation.

---

## Demo

```
Workspace
├── Lakehouse: sales_raw
│       └── Dataflow: transform_orders  ──► Dataset: orders_clean
│                                                   └── Report: Revenue Dashboard
│                                                   └── Report: Ops Summary
└── Pipeline: ingest_customers ──► Lakehouse: customers_raw
                                          └── Notebook: enrich_customers
```

Rendered as an interactive force-directed graph with zoom, filter, and click-to-inspect.

---

## Features

- **Live Fabric API integration** — reads real workspace artifacts via Microsoft Fabric REST API
- **Force-directed graph** — D3.js powered, zoomable, draggable nodes
- **Impact analysis** — click any artifact to highlight all upstream/downstream dependencies
- **Filter by type** — show/hide Lakehouses, Dataflows, Pipelines, Notebooks, Reports
- **Export** — download lineage as JSON or PNG for documentation
- **Multi-workspace** — switch between workspaces from the UI

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI |
| Fabric Integration | Microsoft Fabric REST API, MSAL (Azure AD auth) |
| Frontend | React 18, D3.js (force simulation) |
| Auth | Azure Service Principal / interactive browser login |

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Microsoft Fabric workspace with at least Viewer role
- Azure App Registration (for API access)

### 1. Clone & configure

```bash
git clone https://github.com/mlakshmisunekha/fabric-lineage-explorer.git
cd fabric-lineage-explorer
cp .env.example .env
# Fill in your Azure AD and Fabric workspace details
```

### 2. Backend

```bash
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm start
# Opens at http://localhost:3000
```

---

## Architecture

```
Microsoft Fabric REST API
        │
        ▼
FastAPI Backend (Python)
  ├── /api/workspaces          → list workspaces
  ├── /api/lineage/{ws_id}     → fetch & build lineage graph
  └── /api/artifact/{id}       → artifact detail
        │
        ▼
React + D3.js Frontend
  ├── LineageGraph.jsx          → force-directed node/edge graph
  ├── ArtifactPanel.jsx         → click-to-inspect sidebar
  └── WorkspaceSelector.jsx     → workspace switcher
```

---

## Project Structure

```
fabric-lineage-explorer/
├── src/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── fabric_client.py        # Fabric REST API wrapper
│   ├── lineage_builder.py      # Builds graph from artifact metadata
│   └── models.py               # Pydantic models
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── LineageGraph.jsx
│   │   │   ├── ArtifactPanel.jsx
│   │   │   └── WorkspaceSelector.jsx
│   │   └── api/fabricApi.js
│   └── package.json
├── requirements.txt
├── .env.example
└── README.md
```

---

## Environment Variables

```env
AZURE_TENANT_ID=
AZURE_CLIENT_ID=
AZURE_CLIENT_SECRET=
FABRIC_API_BASE=https://api.fabric.microsoft.com/v1
```

---

## Author

**Lakshmi Sunekha Matlaparthi** · [github.com/mlakshmisunekha](https://github.com/mlakshmisunekha)  
Microsoft Certified: Fabric Analytics Engineer (DP-600) & Fabric Data Engineer (DP-700)
