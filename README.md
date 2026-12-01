# Intellectus

AI-powered educational platform with Flask, MongoDB, Ollama, and Obsidian.

## Prerequisites

- Docker and Docker Compose
- Sufficient disk space and RAM/VRAM for the Ollama base models (`qwen3:8b`, `qwen3:14b`, `qwen3:32b`, `gemma4:31b`)

## Setup

1. Create your `.env` file from the example template and update the secrets:

   ```bash
   cp .env.example .env
   ```

2. Start all services:

   ```bash
   docker compose up -d
   ```

   On first startup, the `ollama-init` container will automatically wait for `intellectus-ollama` and create all required custom models from `./models`:
   - `intent_classifier:latest`
   - `module-leader:latest`
   - `academic_reviewer:latest`
   - `lecturer:latest`
   - `module-identity-agent:latest`
   - `file_name_agent:latest`

   You can monitor model download and creation progress with:

   ```bash
   docker logs -f intellectus-ollama-init
   ```

3. Access the services:
   - **Intellectus Web App:** `http://localhost:5000`
   - **Obsidian (Web UI):** `http://localhost:3000` (or `https://localhost:3001`)
