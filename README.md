# AI Code Assistant

A locally run, intelligent tool for code documentation and test generation, powered by large language models and microservices architecture.

## Overview

AI Code Assistant is a containerized application that automatically generates:
- **Comprehensive code documentation** with docstrings and inline comments
- **Pytest-compatible unit tests** for your Python functions and scripts

The project demonstrates practical implementation of LLM integration, prompt engineering techniques, and microservice architecture using FastAPI, Streamlit, and Ollama.

## Features

- 🤖 **LLM-Powered Analysis:** Uses Ollama with Qwen2.5-Coder for intelligent code understanding
- 📝 **Automatic Documentation:** Generates meaningful docstrings and inline comments
- 🧪 **Test Generation:** Creates runnable pytest test cases with realistic assertions
- 🎨 **Intuitive Web UI:** Clean Streamlit interface for easy code input and result viewing
- 🔧 **RESTful API:** FastAPI backend for programmatic access
- 🐳 **Fully Containerized:** Docker Compose setup for one-command deployment
- ⚡ **GPU Acceleration:** Optional NVIDIA GPU support for faster inference
- 📊 **Structured Output:** JSON-formatted results ready for integration

## Architecture

The application consists of three microservices:

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│  Streamlit UI   │─────▶│  FastAPI API    │─────▶│  Ollama LLM     │
│   (Port 8501)   │      │   (Port 8001)   │      │  (Port 11434)   │
└─────────────────┘      └─────────────────┘      └─────────────────┘
```

**Communication Flow:**
1. User submits code via Streamlit UI
2. UI sends HTTP POST to FastAPI backend
3. Backend constructs optimized prompts
4. Ollama processes request with LLM
5. Structured results flow back through the chain

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (version 20.10 or higher)
- [Docker Compose](https://docs.docker.com/compose/install/) (version 2.0 or higher)
- [Git](https://git-scm.com/downloads)
- (Optional) NVIDIA GPU with Docker GPU support for faster inference

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ai-code-assistant.git
cd ai-code-assistant
```

### 2. Configure Environment (Optional)

The application works with default settings, but you can customize it by editing `docker-compose.yml`:

```yaml
environment:
  - PROVIDER=ollama              # AI provider
  - OLLAMA_MODEL=qwen2.5-coder:3b  # Model to use
  - OLLAMA_BASE_URL=http://ollama:11434
  - USE_MOCK_MODEL=0             # Set to 1 for testing without GPU
```

**Available Models:**
- `qwen2.5-coder:3b` (default, faster, lower VRAM)
- `qwen2.5-coder:7b` (balanced)
- `qwen2.5-coder:14b` (best quality, requires more VRAM)

### 3. Start the Application

```bash
docker-compose up -d
```

This command will:
- Build the FastAPI and Streamlit containers
- Pull the Ollama image
- Download the configured LLM model (first run only, ~2GB)
- Start all three services

### 4. Verify Installation

Check that all services are running:

```bash
docker-compose ps
```

You should see three services:
- `fastapi` (healthy)
- `ui` (running)
- `ollama` (running)

### 5. Access the Application

Open your browser and navigate to:
- **Web UI:** http://localhost:8501
- **API Documentation:** http://localhost:8001/docs
- **API Health Check:** http://localhost:8001/health

## Usage

### Web Interface

1. Navigate to http://localhost:8501
2. Paste your Python code in the text area
3. Click **"Analyse code"**
4. View results in three tabs:
   - **Commented Code:** Your code with added documentation
   - **Unit Tests:** Generated pytest test cases
   - **Raw JSON:** Full API response
5. Download results using the download buttons

### API Usage

You can also interact with the backend API directly:

```bash
curl -X POST http://localhost:8001/analyse \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def add(a: int, b: int) -> int:\n    return a + b"
  }'
```

Response:
```json
{
  "original": "def add(a: int, b: int) -> int:\n    return a + b",
  "commented": "def add(a: int, b: int) -> int:\n    \"\"\"Add two integers and return the result.\"\"\"\n    return a + b",
  "test": "def test_add():\n    assert add(2, 3) == 5\n    assert add(-1, 1) == 0"
}
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PROVIDER` | `ollama` | AI provider (currently only ollama) |
| `OLLAMA_MODEL` | `qwen2.5-coder:3b` | Ollama model name |
| `OLLAMA_BASE_URL` | `http://ollama:11434` | Ollama service URL |
| `USE_MOCK_MODEL` | `0` | Use mock responses (1=yes, 0=no) |
| `API_BASE_URL` | `http://fastapi:8001` | Backend API URL for UI |

### GPU Configuration

If you have an NVIDIA GPU, the application will automatically use it for faster inference. To disable GPU:

1. Remove the `gpus: all` line from `docker-compose.yml`
2. Restart the services

### Model Selection

To change the LLM model:

1. Edit `docker-compose.yml` and update `OLLAMA_MODEL`
2. Restart services: `docker-compose restart fastapi`
3. Wait for Ollama to download the new model

## Project Structure

```
ai-code-assistant/
├── docker-compose.yml      # Service orchestration
├── Dockerfile             # Container build instructions
├── pyproject.toml         # Python dependencies
├── main.py               # FastAPI backend
├── model.py              # LLM integration logic
├── promt.py              # Prompt engineering templates
└── streamlit_app.py      # Web UI implementation
```

## Technologies

- **Backend:** Python 3.11+, FastAPI, Pydantic, httpx, Uvicorn
- **Frontend:** Streamlit
- **AI/ML:** Ollama, Qwen2.5-Coder LLM
- **Infrastructure:** Docker, Docker Compose
- **Package Management:** uv

## Troubleshooting

### Services Won't Start

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose down
docker-compose up -d
```

### Ollama Model Download Stuck

The first run downloads the LLM model which can take several minutes. Check progress:

```bash
docker-compose logs ollama
```

### API Connection Error in UI

1. Verify FastAPI is running: `curl http://localhost:8001/health`
2. Check the API URL in UI Settings
3. Restart the UI service: `docker-compose restart ui`

### Out of Memory (GPU)

If you encounter CUDA OOM errors:
1. Use a smaller model (e.g., `qwen2.5-coder:3b`)
2. Reduce `num_ctx` in `model.py`
3. Set `USE_MOCK_MODEL=1` for testing without GPU

## Development

### Running Without Docker

```bash
# Install dependencies
pip install -r requirements.txt

# Start Ollama separately
ollama serve

# Start FastAPI
uvicorn main:app --reload --port 8001

# Start Streamlit
streamlit run streamlit_app.py --server.port 8501
```

### Mock Mode

For development without GPU:

```bash
USE_MOCK_MODEL=1 docker-compose up
```

## Stopping the Application

```bash
# Stop services
docker-compose down

# Stop and remove volumes (will delete downloaded models)
docker-compose down -v
```

## Future Enhancements

- [ ] Support for multiple LLM providers (OpenAI, Anthropic, etc.)
- [ ] RAG integration for context-aware analysis
- [ ] Batch processing for multiple files
- [ ] Code quality metrics and complexity analysis
- [ ] Support for additional programming languages
- [ ] Caching layer for common code patterns

## License

This project is available for educational purposes.

## Contact

For questions or feedback, please open an issue on GitHub.

---

**Note:** This application requires significant computational resources for LLM inference. GPU acceleration is recommended for optimal performance. Please ensure your system meets the necessary requirements before deployment. Qwen2.5-coder model recommends at least 8GB of VRAM for the 3B model.