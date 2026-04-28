"""
Checks de manejo de errores del servidor.

Un HTTP 500 al hacer fuzzing sugiere que el backend no valida correctamente
la entrada, lo que puede ser síntoma de fallos de seguridad más graves
(injection, null pointer, stack overflow en el backend, etc.).
"""

import logging

log = logging.getLogger(__name__)


def check_server_error(response_data: dict) -> dict | None:
    """
    Detecta respuestas 5xx del servidor durante el fuzzing.

    Un 500 provocado por un payload de fuzz indica que:
    - El backend no valida la entrada antes de procesarla.
    - Puede haber stack traces visibles en el body (information disclosure).
    - En casos graves: SQL injection, command injection, etc.

    Returns:
        Dict con el hallazgo, o None si no aplica.
    """
    if "error" in response_data:
        return None

    status = response_data.get("status_code")

    if status is None:
        return None

    if 500 <= status <= 599:
        body = response_data.get("body", "")

        # Detectar stack traces o mensajes de debug en el body
        stack_trace_indicators = [
            "traceback",
            "exception",
            "stack trace",
            "at line",
            "sqlexception",
            "syntaxerror",
            "nullpointerexception",
            "error in",
            "undefined",
        ]
        body_lower = body.lower()
        leak_detected = any(kw in body_lower for kw in stack_trace_indicators)

        severity = "High"
        detail   = "Stack trace o información de debug detectada en el body" if leak_detected else \
                   f"Error {status} sin stack trace visible"

        return {
            "type":        "Server Error (5xx)",
            "severity":    severity,
            "description": (
                f"El servidor ha respondido con HTTP {status} ante un payload de fuzzing. "
                "Indica ausencia de validación de entrada. "
                + ("Se detecta posible information disclosure en el body de la respuesta. " if leak_detected else "")
                + "Revisar si puede explotarse para SQL/Command Injection."
            ),
            "url":         response_data.get("url"),
            "method":      response_data.get("method"),
            "status_code": status,
            "detail":      detail,
        }

    return None