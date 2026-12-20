import os
import secrets

from dotenv import load_dotenv

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

load_dotenv()

API_KEY = os.getenv("DATAOPS_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "DATAOPS_API_KEY is not configured"
    )

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)

def verify_api_key(
    provided_key: str | None = Security(api_key_header)
):

    if not provided_key or not secrets.compare_digest(
        provided_key.encode("utf-8"),
        API_KEY.encode("utf-8")
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "APIKey"}
        )