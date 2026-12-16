
from fastapi import FastAPI

from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router

app = FastAPI(
    title="DataOps Intelligence API",
    description="AI-powered Data Engineering Troubleshooting Assistant",
    version="1.0.0"
)

# Register routers
app.include_router(chat_router)
app.include_router(documents_router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}
