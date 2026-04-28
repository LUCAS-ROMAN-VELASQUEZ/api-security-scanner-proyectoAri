"""
Cliente HTTP del scanner.

Recibe un httpx.Client reutilizable (creado en main.py) para evitar
abrir y cerrar una conexión TCP por cada petición — especialmente
importante cuando se fuzzean muchos parámetros.
"""

import logging

import httpx

log = logging.getLogger(__name__)

# Tamaño máximo del body que guardamos para no saturar memoria
MAX_BODY_BYTES = 8_192  # 8 KB


def send_request(client: httpx.Client, method: str, url: str) -> dict:
    """
    Envía una petición HTTP y devuelve un dict con los datos relevantes.

    Args:
        client:  httpx.Client con timeout y SSL ya configurados.
        method:  Método HTTP (GET, POST, PUT, DELETE, …).
        url:     URL completa a la que hacer la petición.

    Returns:
        Dict con: url, method, status_code, headers, body.
        En caso de error de red: dict con 'error'.
    """
    try:
        response = client.request(method=method, url=url)
        return {
            "url":         url,
            "method":      method,
            "status_code": response.status_code,
            "headers":     dict(response.headers),
            # Truncamos el body para evitar almacenar respuestas gigantes
            "body":        response.text[:MAX_BODY_BYTES],
        }

    except httpx.TimeoutException:
        log.debug(f"Timeout al conectar con {url}")
        return {"url": url, "method": method, "error": "timeout"}

    except httpx.ConnectError as e:
        log.debug(f"Error de conexión con {url}: {e}")
        return {"url": url, "method": method, "error": f"connection_error: {e}"}

    except httpx.RequestError as e:
        log.debug(f"Error de request en {url}: {e}")
        return {"url": url, "method": method, "error": str(e)}