import json
import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# no need to log these
SKIP_PATHS = ["/docs", "/redoc", "/openapi.json"]


class RouterLoggingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, logger):
        self._logger = logger
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        if request.url.path in SKIP_PATHS:
            return await call_next(request)

        request_id = uuid.uuid4().hex
        request.state.request_id = request_id

        await self.set_body(request)

        path = request.url.path
        if request.query_params:
            path += f"?{request.query_params}"

        try:
            body = await request.json()
        except Exception:
            body = {}

        self._logger.info(
            f"Request for REQUEST ID: {request_id} method: {request.method} Path: {path}, "
            f"Headers: {dict(request.headers)}, Body: {body}"
        )

        start_time = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            self._logger.exception(f"Unhandled error for REQUEST ID: {request_id}")
            raise
        time_taken = time.perf_counter() - start_time

        # read the response body for logging and then put it back
        chunks = [chunk async for chunk in response.body_iterator]
        response_body = b"".join(chunks)
        try:
            response_data = json.loads(response_body.decode())
        except Exception:
            response_data = response_body.decode(errors="replace")

        self._logger.info(
            f"Response for REQUEST ID: {request_id} time taken: {time_taken:0.4f}s "
            f"status: {response.status_code} response: {response_data}"
        )

        response.body_iterator = AsyncIteratorWrapper([response_body])
        return response

    async def set_body(self, request: Request):
        # lets the body be read here and again in the endpoint
        receive_ = await request._receive()

        async def receive():
            return receive_

        request._receive = receive


class AsyncIteratorWrapper:
    def __init__(self, obj):
        self._it = iter(obj)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            value = next(self._it)
        except StopIteration:
            raise StopAsyncIteration
        return value
