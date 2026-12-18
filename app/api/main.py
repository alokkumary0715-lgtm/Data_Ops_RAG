from fastapi import FastAPI

from app.core.logging_config import setup_logging
from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router

import logging

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="DataOps Intelligence API",
    description="AI-powered Data Engineering Troubleshooting Assistant",
    version="1.0.0"
)

app.include_router(chat_router)
app.include_router(documents_router)

logger.info("DataOps Intelligence API initialized")


@app.get("/health")
def health_check():
    return {"status": "healthy"}