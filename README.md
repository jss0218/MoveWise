# MoveWise

MoveWise is a neighborhood intelligence platform for home buyers.
It turns a raw address search into a structured, source-backed report on local safety, mobility, schools, infrastructure, resident sentiment, and recent area news so buyers can make faster and better decisions.

## Why MoveWise

Buying a home is often the biggest purchase someone makes, but neighborhood research is fragmented across dozens of tabs.
MoveWise unifies that workflow into one report experience:

- Address search with location suggestions
- Multi-source area intelligence in a single response payload
- Source-linked resident and news context
- Buyer-friendly interpretation of numbers and scales
- Follow-up Q&A grounded in the generated report context

## Core Capabilities

- Neighborhood report generation from a single search input
- Sectioned results for:
  - Safety
  - What Residents Say
  - Flood and Climate Risk
  - Getting Around
  - Schools
  - Property and Investment
  - Infrastructure and Complaints
  - Recent News
- Conversational follow-up chat tied to the report context
- API-first backend for easy extension and integrations

## Architecture

MoveWise uses a modern two-tier architecture:

- Frontend client for search, report visualization, and chat
- Backend API for orchestration, data retrieval, scoring, caching, and response assembly

Data flows through source adapters, then into an orchestration layer that normalizes outputs into a consistent report schema for the UI.

## Tech Stack

### Frontend

- React 18
- Vite 5
- React Router 6
- Axios
- Tailwind CSS

### Backend

- Python 3
- Flask 3
- flask-cors
- python-dotenv
- requests

### Orchestration and Intelligence Layer

- LangChain
- Anthropic Claude integration
- Retrieval-friendly vector store boundary (Pinecone-compatible)

### Data and Performance

- Redis-compatible cache boundary
- Parallel data-source execution with thread pool fan-out

