from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from model import reply
from model import PROVIDER, OLLAMA_MODEL, OLLAMA_BASE_URL, os

app = FastAPI(
    title="AI Code Assistant",
    description="This API requesting AI agent to assist with unit test and comment generation",
    version="1.0.0"
)

# Request model for code
class CodeRequest(BaseModel):
    code: str

    class Config:
        schema_extra = {
            "example": {
                "code": "def add(a, b):\n    return a + b"
            }
        }

# Response from AI generation. 
class AnalysisResult(BaseModel):
    original: str
    commented: str
    test: str

    class Config:
        schema_extra = {
            "example": {
                "original": "def add(a: int, b: int) -> int:\n    return a + b",
                "commented": "# This function adds two integers and returns the result\n"
                             "def add(a: int, b: int) -> int:\n    return a + b",
                "test": "def test_add():\n"
                        "    assert add(2, 3) == 5\n"
                        "    assert add(-1, 1) == 0"
            }
        }

@app.get("/health", summary="Health check", description="Basic liveness probe for the API.")
def health():
    return {"status": "ok"}

@app.post("/analyse", 
          response_model=AnalysisResult,
          summary="Analyze code",
          description="This endpoint takes a code, generates comments and tests for it"
)
def analyze_code(request: CodeRequest) -> AnalysisResult:
    try:
        result = reply(request.code) # Return dict original, commented, test
        return AnalysisResult(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Internal Server Error

@app.get("/meta/provider", summary="Active provider & model")
def meta_provider():
    return {
        "provider": PROVIDER,
        "ollama_model": OLLAMA_MODEL,
        "ollama_base": OLLAMA_BASE_URL,
        "USE_MOCK_MODEL": os.getenv("USE_MOCK_MODEL", "0"),
    }