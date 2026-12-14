# AI Workflow Automation with Tool Calling

An AI-powered workflow automation application built with Python, FastAPI, React, and support for local and cloud LLM providers.

The project demonstrates how Large Language Models (LLMs) can interact with external tools through structured tool calling, allowing an AI agent to perform calculations, analyze text, and execute other predefined operations.

## Live Demo

Try the deployed application:

**[AI Workflow Automation – Live Demo](https://ai-workflow-frontend-u2wo.onrender.com/)**

The application is hosted on Render and uses Groq for cloud LLM inference.

## Project Goals

- Build an AI agent with tool-calling capabilities.
- Support both local LLM inference using Ollama and cloud inference using Groq.
- Implement a flexible LLM provider configuration.
- Validate tool arguments using Pydantic.
- Execute tools through a controlled Python tool dispatcher.
- Expose the agent through a REST API built with FastAPI.
- Provide an interactive chat interface using React and TypeScript.
- Add automated tests and prepare the application for Docker-based deployment.


## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.14, FastAPI |
| Frontend | React, TypeScript, Tailwind CSS |
| LLM Providers | Ollama (local), Groq API (cloud) |
| Local LLM | Qwen3 4B |
| Cloud LLM | Groq (`openai/gpt-oss-20b` by default) |
| Tool Validation | Pydantic |
| HTTP Client | HTTPX |
| Testing | pytest, pytest-cov |
| Code Quality | Ruff |
| Containerization | Docker, Docker Compose |
| Package Management | uv |
| Frontend Build Tool | Vite |

## Architecture

The application follows a modular architecture that separates the user interface, API layer, AI agent, tool execution, and language model.

### System Overview

```mermaid
flowchart TD
    A["React Frontend<br/>Chat User Interface"] -->|HTTP| B["FastAPI Backend<br/>API Endpoints"]
    B --> C["AI Agent<br/>Tool Calling Loop"]
    C --> D["Tool Dispatcher<br/>Validation and Execution"]
    D --> E["Available Tools<br/>Calculator, Text Statistics, Simulated Weather"]
    C <-->|Chat and tool results| F["LLM Provider"]
    F --> G["Ollama + Qwen3 4B<br/>Local Inference"]
    F --> H["Groq API<br/>Cloud Inference"]
```

### Agent Workflow

1. The user submits a message through the React chat interface.
2. The frontend sends an HTTP request to the FastAPI backend.
3. FastAPI validates the request and passes it to the AI agent.
4. The agent sends the conversation and available tool definitions to the configured LLM provider (Ollama or Groq).
5. The LLM either returns a normal response or requests a tool execution.
6. The tool dispatcher validates the requested tool and its arguments using Pydantic.
7. The selected Python function executes and returns its result.
8. The result is sent back to the LLM, which generates the final response.
9. FastAPI returns the response to the frontend.

Tool execution is restricted to explicitly registered functions. The LLM can request a tool, but Python controls which operations are actually executed.

## Available Tools

The AI agent currently supports three tools:

| Tool | Description | Example |
|---|---|---|
| `calculate` | Safely evaluates basic arithmetic expressions | `Calculate (25 + 15) * 2` |
| `count_words` | Counts words, characters, and sentences | `Analyze this text: AI makes automation easier.` |
| `get_weather` | Returns simulated weather information | `What's the weather in Madrid?` |

### Tool Execution and Validation

- Tool arguments are validated using Pydantic schemas.
- Only registered tools can be executed.
- Unknown tools and invalid arguments are rejected.
- The calculator evaluates expressions using Python's Abstract Syntax Tree (AST), rather than unrestricted `eval()`.
- Tool execution results are returned to the AI agent for its final response.

**Note:** The weather tool currently returns simulated data. It does not connect to a live weather service.

## Prerequisites

Before running the application, make sure you have installed:

- Python 3.14 or compatible version
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/)
- [Node.js](https://nodejs.org/) and npm
- [Git](https://git-scm.com/)

The application uses the `qwen3:4b` model through Ollama.

## Installation and Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/MarinaAndersen1371/ai-workflow-automation.git
cd ai-workflow-automation
```

### 2. Install Python dependencies

```bash
uv sync
```

### 3. Download the Ollama model

Make sure Ollama is running, then execute:

```bash
ollama pull qwen3:4b
```

### 4. Start the backend

From the project root, run:

```bash
uv run uvicorn ai_workflow_automation.api:app --reload
```

The FastAPI backend will be available at:

- API: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### 5. Install frontend dependencies

Open a second terminal:

```bash
cd frontend
npm install
```

### 6. Start the frontend

In the same terminal:

```bash
npm run dev
```

The React application will be available at:

http://localhost:5173

### 7. Start using the application

Open http://localhost:5173 in your browser and send a message to the AI assistant.

Keep the backend, frontend, and Ollama services running while using the application.

## Testing and Code Quality

The project includes automated tests for the AI agent, tool dispatcher, and FastAPI endpoints.

### Run automated tests

From the project root:

```bash
uv run pytest
```

### Run tests with coverage

```bash
uv run pytest --cov=ai_workflow_automation --cov-report=term-missing
```

### Run Ruff checks

Check code quality:

```bash
uv run ruff check .
```

Check formatting:

```bash
uv run ruff format --check .
```

### Apply automatic formatting

```bash
uv run ruff format .
```

## LLM Provider Configuration

The application supports two LLM providers:

- **Ollama:** Runs models locally using Ollama. The default configuration uses Qwen3 4B.
- **Groq:** Uses the Groq API for cloud-based inference.

### Configure the Provider

Create a `.env` file in the project root using `.env.example` as a template:

```bash
cp .env.example .env
```

Configure the desired provider:

**Option 1: Ollama (local inference)**

```env
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
```

**Option 2: Groq (cloud inference)**

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

For Groq, obtain an API key from [Groq Console](https://console.groq.com/keys).

The application uses the same tool definitions, validation, and execution logic with both providers. Only the LLM inference provider changes.

**Note:** Keep `.env` private. Never commit API keys or other secrets to GitHub.



## Docker Setup

The application can be started using Docker Compose or by pulling the published Docker images from GitHub Container Registry (GHCR).

### Prerequisites

- Docker Desktop
- `.env` file configured using `.env.example`
- For local inference: Ollama running locally with Qwen3 4B downloaded.
- For cloud inference: a valid Groq API key.

### Published Docker Images

Both Docker images are publicly available on GitHub Container Registry:

| Component | Docker Image |
|---|---|
| Backend | `ghcr.io/marinaandersen1371/ai-workflow-backend:latest` |
| Frontend | `ghcr.io/marinaandersen1371/ai-workflow-frontend:latest` |

Pull the images:

```bash
docker pull ghcr.io/marinaandersen1371/ai-workflow-backend:latest
docker pull ghcr.io/marinaandersen1371/ai-workflow-frontend:latest
```

Package links:

- [Backend Docker Image](https://github.com/users/MarinaAndersen1371/packages/container/ai-workflow-backend)
- [Frontend Docker Image](https://github.com/users/MarinaAndersen1371/packages/container/ai-workflow-frontend)

### Start the Application

Build and start both containers:

```bash
docker compose up --build -d
```

Access the application:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API documentation: http://localhost:8000/docs

### Stop the Application

```bash
docker compose stop
```

Restart the containers:

```bash
docker compose start
```

To rebuild the frontend after configuration changes:

```bash
docker compose up --build -d frontend
```

**Note:** When using Ollama, the backend container connects to the Ollama runtime on the host machine through `host.docker.internal`. When using Groq, the backend connects to the Groq API using the credentials configured in `.env`.

The published Docker images are available separately through GHCR. The Docker Compose configuration above builds the application from the repository source code.


## Project Structure

```text
ai-workflow-automation/
│
├── frontend/
│   ├── src/
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── App.tsx
│   │   └── index.css
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.ts
│
├── src/
│   └── ai_workflow_automation/
│       ├── __init__.py
│       ├── agent.py
│       ├── api.py
│       ├── api_schemas.py
│       ├── logging_config.py
│       ├── tool_dispatcher.py
│       ├── tool_schemas.py
│       └── tools.py
│
├── tests/
│   ├── test_agent.py
│   ├── test_api.py
│   └── test_tool_dispatcher.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── README.md
└── uv.lock
```

