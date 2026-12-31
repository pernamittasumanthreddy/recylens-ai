"""Defensive HTTP security headers middleware for RecycLens AI."""

from __future__ import annotations


class SecurityHeadersMiddleware:
    """Attach baseline hardening headers without breaking local media previews."""

    def __init__(self, get_response) -> None:
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Referrer-Policy", "same-origin")
        response.setdefault("Permissions-Policy", "geolocation=(), microphone=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response
