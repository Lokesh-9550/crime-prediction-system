"""Consistent JSON error handling.

Every error -- whether raised deliberately via :class:`ApiError` or by Flask /
Werkzeug -- is returned as JSON of the shape::

    {"error": {"code": "missing_description", "message": "..."}}
"""
from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """An application error that maps to a JSON response with a status code."""

    def __init__(self, message, status_code=400, code="bad_request"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


def _error_response(code, message, status):
    response = jsonify({"error": {"code": code, "message": message}})
    response.status_code = status
    return response


def register_error_handlers(app):
    """Attach JSON error handlers to the Flask app."""

    @app.errorhandler(ApiError)
    def _handle_api_error(err):
        return _error_response(err.code, err.message, err.status_code)

    @app.errorhandler(400)
    def _handle_400(err):
        message = getattr(err, "description", "Bad request.")
        return _error_response("bad_request", message, 400)

    @app.errorhandler(404)
    def _handle_404(err):
        return _error_response("not_found", "The requested resource was not found.", 404)

    @app.errorhandler(405)
    def _handle_405(err):
        return _error_response("method_not_allowed", "Method not allowed for this endpoint.", 405)

    @app.errorhandler(HTTPException)
    def _handle_http_exception(err):
        return _error_response(
            err.name.lower().replace(" ", "_"),
            err.description or err.name,
            err.code or 500,
        )

    @app.errorhandler(Exception)
    def _handle_unexpected(err):  # pragma: no cover - safety net
        return _error_response("internal_error", "An internal server error occurred.", 500)
