"""Tests for defensive HTTP security headers middleware."""

from django.http import HttpResponse
from django.test import RequestFactory

from apps.core.middleware import SecurityHeadersMiddleware


def test_middleware_sets_security_headers():
    req = RequestFactory().get("/api/v1/health/")
    mw = SecurityHeadersMiddleware(lambda r: HttpResponse("ok"))
    res = mw(req)
    assert res["X-Content-Type-Options"] == "nosniff"
    assert res["Referrer-Policy"] == "same-origin"
    assert "geolocation=()" in res["Permissions-Policy"]
