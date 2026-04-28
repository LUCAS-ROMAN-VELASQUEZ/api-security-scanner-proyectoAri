"""
Generador de payloads de fuzzing.

Los valores están organizados por categoría para que el reporte pueda
indicar qué tipo de prueba provocó el error (boundary, injection, etc.).
"""

from typing import Any


# ─── Payloads por categoría ────────────────────────────────────────────────────

_INTEGER_PAYLOADS: list[Any] = [
    # Boundary / edge cases
    0,
    -1,
    999_999_999,
    -999_999_999,
    2**31 - 1,   # INT32_MAX
    2**31,       # INT32_MAX + 1 (overflow en algunos backends)
    # Tipos incorrectos
    "aaa",
    "",
    " ",
    # Inyección SQL básica
    "1 OR 1=1",
    "1; DROP TABLE users--",
]

_STRING_PAYLOADS: list[Any] = [
    # Vacío y espacios
    "",
    " ",
    "\t\n",
    # Long string (buffer overflow / DoS básico)
    "A" * 1000,
    "A" * 10_000,
    # XSS
    "<script>alert(1)</script>",
    '"><img src=x onerror=alert(1)>',
    # SQL Injection
    "' OR '1'='1",
    "' OR 1=1--",
    "'; DROP TABLE users--",
    # Path traversal
    "../../etc/passwd",
    "..%2F..%2Fetc%2Fpasswd",
    # Template injection
    "{{7*7}}",
    "${7*7}",
    # Null byte
    "test\x00",
    # Unicode edge cases
    "\u0000",
    "ñ€🔥",
]

_BOOLEAN_PAYLOADS: list[Any] = [
    "true",
    "false",
    "1",
    "0",
    "",
    "yes",
    "null",
]

_NUMBER_PAYLOADS: list[Any] = [
    0.0,
    -1.0,
    1e308,          # Cerca de float max
    float("inf"),   # Infinito — algunos parsers lo rechazan mal
    "NaN",
    "",
    "abc",
]


def generate_fuzz_values(param_type: str) -> list[Any]:
    """
    Devuelve la lista de payloads de fuzzing para un tipo de parámetro dado.

    Args:
        param_type: Tipo OpenAPI: 'integer', 'string', 'boolean', 'number', etc.

    Returns:
        Lista de valores a probar. Nunca contiene None para evitar URLs inválidas.
    """
    type_map = {
        "integer": _INTEGER_PAYLOADS,
        "string":  _STRING_PAYLOADS,
        "boolean": _BOOLEAN_PAYLOADS,
        "number":  _NUMBER_PAYLOADS,
    }

    payloads = type_map.get(param_type, _STRING_PAYLOADS)

    # Filtrar None explícitamente — str(None) → "None" es un valor sin sentido
    return [v for v in payloads if v is not None]