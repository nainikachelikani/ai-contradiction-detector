# AI Literature Contradiction Detector 🔬

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)

An asynchronous microservice application that automatically detects and explains logical contradictions between scientific claims. Designed with a cascading inference pipeline to optimize latency, compute, and scalability.

## Overview & System Architecture

Large Language Models (LLMs) are computationally expensive. Sending every pair of claims to an LLM for comparison creates massive bottlenecks. This system solves that problem using a two-tier cascading architecture:

*   **Layer 1 (The Filter):** Incoming requests are processed by a lightweight Cross-Encoder (`DeBERTa-v3-xsmall`) fine-tuned for Natural Language Inference (NLI). It computes the contradiction probability in ~50ms.
*   **Layer 2 (The Explainer):** Only if a contradiction is mathematically detected does the system asynchronously wake up a local LLM (Llama 3.2 via Ollama) to stream a detailed explanation of the discrepancy.

### Tech Stack
*   **Frontend:** React.js (Vite) utilizing `ReadableStream` for real-time SSE parsing.
*   **Backend:** FastAPI (Python) for asynchronous non-blocking I/O and Pydantic for data validation.
*   **AI Engine:** Hugging Face `sentence-transformers` and Ollama (C++ inference engine).
*   **DevOps:** Docker & Docker Compose for isolated microservice orchestration.

## Installation & Usage

This project is fully containerized. You do not need to install Python or Node.js on your host machine to run it.

1.  **Clone the repository**
    `git clone https://github.com/<your-username>/ai-contradiction-detector.git`
2.  **Launch the cluster**
    `docker-compose up --build`
3.  **Access the interfaces**
    Navigate to `http://localhost:5173` for the UI, or `http://localhost:8000/docs` to test the API directly.

## API Reference

### `POST /analyze/stream`
Streams the LLM's explanation token-by-token using Server-Sent Events (SSE).

**Request Body (JSON):**
```json
{
  "claim_a": "Method X improves classification accuracy by 15%.",
  "claim_b": "Method X provides no statistically significant improvement."
}
