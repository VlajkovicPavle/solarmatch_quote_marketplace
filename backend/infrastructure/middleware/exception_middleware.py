import json
import logging
from http import HTTPStatus
from uuid import uuid4

from django.core.exceptions import BadRequest, PermissionDenied, SuspiciousOperation
from django.http import Http404, HttpRequest, JsonResponse
from django.http.multipartparser import MultiPartParserError
from django.utils.deprecation import MiddlewareMixin
from django.utils.log import log_response

logger = logging.getLogger("solarmatch.http_errors")


class ExceptionMiddleware(MiddlewareMixin):
    _ERROR_DETAILS = {
        Http404: (HTTPStatus.NOT_FOUND, "not_found", "Resource not found.", "info"),
        PermissionDenied: (HTTPStatus.FORBIDDEN, "forbidden", "Access denied.", "info"),
        SuspiciousOperation: (
            HTTPStatus.BAD_REQUEST,
            "bad_request",
            "Invalid request.",
            "warning",
        ),
        (BadRequest, MultiPartParserError): (
            HTTPStatus.BAD_REQUEST,
            "bad_request",
            "Invalid request.",
            "info",
        ),
        Exception: (
            HTTPStatus.INTERNAL_SERVER_ERROR,
            "internal_error",
            "An unexpected error occurred.",
            "error",
        ),
    }

    def process_exception(
        self, request: HttpRequest, exception: Exception
    ) -> JsonResponse:
        status, code, message, level = next(
            details
            for exception_type, details in self._ERROR_DETAILS.items()
            if isinstance(exception, exception_type)
        )
        reference_id = str(uuid4())
        response = JsonResponse(
            {"error": {"code": code, "message": message, "reference_id": reference_id}},
            status=status,
        )
        log_response(
            json.dumps(
                {
                    "level": level.upper(),
                    "event": "http_exception",
                    "outcome": "failure",
                    "status": status,
                    "code": code,
                    "reference_id": reference_id,
                }
            ),
            response=response,
            logger=logger,
            level=level,
        )
        return response
