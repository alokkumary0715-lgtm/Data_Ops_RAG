import time
import math

from collections import deque
from threading import Lock

from fastapi import HTTPException, Depends

from app.core.security import verify_api_key


MAX_REQUESTS = 5
WINDOW_SECONDS = 60

request_history = deque()
lock = Lock()


def check_rate_limit(
    _: None = Depends(verify_api_key)
):

    with lock:

        now = time.monotonic()

        while (
            request_history
            and now - request_history[0]
            >= WINDOW_SECONDS
        ):
            request_history.popleft()

        if len(request_history) >= MAX_REQUESTS:

            retry_after = math.ceil(
                WINDOW_SECONDS
                - (now - request_history[0])
            )

            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded",
                headers={
                    "Retry-After": str(retry_after)
                }
            )

        request_history.append(now)