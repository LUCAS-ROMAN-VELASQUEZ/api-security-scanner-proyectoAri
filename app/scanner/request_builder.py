"""
Constructor de URLs a partir de la spec OpenAPI.

Sustituye path params ({petId} → 1) y añade query string cuando procede.
"""

import logging
from urllib.parse import urlencode, quote

log = logging.getLogger(__name__)


def build_url(
    base_url: str,
    path: str,
    path_params: dict | None = None,
    query_params: dict | None = None,
) -> str:
    """
    Construye la URL final combinando base_url, path, path params y query params.
    """
    final_path = path

    if path_params:
        for key, value in path_params.items():
            token = f"{{{key}}}"
            safe_value = quote(str(value), safe="")
            final_path = final_path.replace(token, safe_value)

    if "{" in final_path:
        log.warning(f"URL con tokens sin resolver: {final_path}")

    url = f"{base_url.rstrip('/')}{final_path}"

    if query_params:
        safe_params = {
            key: "" if value is None else str(value)
            for key, value in query_params.items()
        }
        url = f"{url}?{urlencode(safe_params)}"

    return url