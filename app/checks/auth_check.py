"""
Checks de autenticación y seguridad de cabeceras HTTP.

Analiza las respuestas buscando indicios de endpoints no protegidos
y cabeceras de seguridad ausentes.
"""

import logging

log = logging.getLogger(__name__)

# Cabeceras de seguridad recomendadas por OWASP
SECURITY_HEADERS = {
    "x-content-type-options":    "Previene MIME-type sniffing",
    "x-frame-options":           "Protege contra clickjacking",
    "strict-transport-security": "Fuerza HTTPS (HSTS)",
    "content-security-policy":   "Restringe fuentes de contenido (CSP)",
    "x-xss-protection":          "Protección XSS en navegadores legacy",
}


def check_public_endpoint(response_data: dict) -> dict | None:
    """
    Detecta si un endpoint responde con 200 sin ninguna cabecera de autenticación.

    Un 200 sin autenticación puede ser legítimo (endpoint público) o un
    problema de control de acceso. Lo marcamos como Medium para revisión manual.

    Returns:
        Dict con el hallazgo, o None si no aplica.
    """
    if "error" in response_data:
        return None

    status = response_data.get("status_code")
    headers = response_data.get("headers", {})
    lower_headers = {k.lower(): v for k, v in headers.items()}

    if status == 200:
        # Detectar si hay algún tipo de control de acceso en la respuesta
        auth_indicators = [
            "www-authenticate",
            "x-ratelimit-limit",
            "authorization",
        ]
        has_auth_header = any(h in lower_headers for h in auth_indicators)

        return {
            "type":        "Public Endpoint (no autenticación)",
            "severity":    "Medium",
            "description": (
                "El endpoint devuelve HTTP 200 sin requerir autenticación. "
                "Puede ser un endpoint público legítimo o un fallo de control de acceso. "
                "Requiere revisión manual."
            ),
            "url":         response_data.get("url"),
            "method":      response_data.get("method"),
            "status_code": status,
            "detail":      "Auth header presente" if has_auth_header else "Sin indicios de autenticación",
        }

    return None


def check_missing_security_headers(response_data: dict) -> list[dict]:
    """
    Comprueba la ausencia de cabeceras de seguridad HTTP recomendadas por OWASP.

    Returns:
        Lista de hallazgos (puede ser vacía).
    """
    if "error" in response_data:
        return []

    headers = response_data.get("headers", {})
    lower_headers = {k.lower(): v for k, v in headers.items()}
    findings = []

    for header, description in SECURITY_HEADERS.items():
        if header not in lower_headers:
            findings.append({
                "type":        "Missing Security Header",
                "severity":    "Low",
                "description": (
                    f"Cabecera '{header}' ausente. {description}. "
                    "Referencia: OWASP Secure Headers Project."
                ),
                "url":         response_data.get("url"),
                "method":      response_data.get("method"),
                "status_code": response_data.get("status_code"),
                "detail":      f"Cabecera faltante: {header}",
            })

    return findings