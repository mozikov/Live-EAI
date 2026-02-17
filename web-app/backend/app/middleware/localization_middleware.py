from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.services.translation_manager import TranslationManager


class LocalizationMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.translation_manager = TranslationManager()

    async def dispatch(  # type: ignore
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Awaitable[Response]:
        accept_language = request.headers.get(
            "Accept-Language", self.translation_manager.get_default_locale()
        )
        self.translation_manager.set_locale(accept_language)
        response = await call_next(request)

        return response  # type: ignore
