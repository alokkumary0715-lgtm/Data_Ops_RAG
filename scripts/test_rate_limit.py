from app.core.rate_limit import check_rate_limit
from fastapi import HTTPException


for i in range(6):

    try:
        check_rate_limit(None)
        print(i + 1, "ALLOWED")

    except HTTPException as e:
        print(i + 1, e.status_code, e.detail)