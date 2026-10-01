from fastapi import FastAPI

app = FastAPI(title = "Codesmith AI",
              description = "AI-powered software enginerring platform",
              version = "0.1.0")

@app.get("/")
def root():
    return {
        "name": "CodeSmith AI",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
