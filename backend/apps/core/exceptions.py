"""Centralized DRF exception handler producing clean structured JSON errors."""

from __future__ import annotations

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("recyclens.api")


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        return Response(
            {
                "error": True,
                "status_code": response.status_code,
                "detail": response.data.get("detail") if isinstance(response.data, dict) else response.data,
                "errors": response.data,
            },
            status=response.status_code,
        )

    if isinstance(exc, DjangoValidationError):
        return Response(
            {
                "error": True,
                "status_code": status.HTTP_400_BAD_REQUEST,
                "detail": "Validation failed.",
                "errors": exc.message_dict if hasattr(exc, "message_dict") else exc.messages,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    logger.exception("Unhandled API exception in %s", context.get("view"))
    return Response(
        {
            "error": True,
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "detail": "An internal server error occurred while processing the request.",
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
