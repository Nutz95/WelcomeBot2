"""Same-origin MJPEG proxy. Upstream URL comes from the wired camera host."""

from __future__ import annotations

from collections.abc import AsyncIterator

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from welcomebot.welcome_state import welcome_state

router = APIRouter()


class CamStreamBody:
    """Pull upstream MJPEG bytes without a nested generator function."""

    def __init__(self, upstream: str) -> None:
        self._upstream = upstream
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(3.0, read=None))
        self._response: httpx.Response | None = None

    async def open(self) -> str:
        """Connect to the camera and return the upstream content type."""
        try:
            response = await self._client.send(
                self._client.build_request("GET", self._upstream),
                stream=True,
            )
        except httpx.HTTPError as error:
            await self._client.aclose()
            raise HTTPException(
                status_code=502,
                detail=f"Camera stream unreachable: {self._upstream} ({error})",
            ) from error
        self._response = response
        return response.headers.get("content-type", "multipart/x-mixed-replace")

    async def iter_bytes(self) -> AsyncIterator[bytes]:
        """Yield upstream chunks, then close the client."""
        response = self._response
        try:
            if response is None:
                return
            async for block in response.aiter_bytes():
                yield block
        finally:
            if response is not None:
                await response.aclose()
            await self._client.aclose()


@router.get("/cam/stream")
async def cam_stream(request: Request) -> StreamingResponse:
    """Relay the MaixCam MJPEG stream through this host."""
    body = CamStreamBody(welcome_state(request).cam_stream_url)
    media = await body.open()
    return StreamingResponse(body.iter_bytes(), media_type=media)
