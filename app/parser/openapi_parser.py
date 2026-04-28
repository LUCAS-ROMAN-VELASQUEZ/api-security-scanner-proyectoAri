"""
Parser de especificaciones OpenAPI 3.x (JSON / YAML).
"""

import json
import logging

import yaml

log = logging.getLogger(__name__)

# Métodos HTTP válidos — se usan para ignorar claves de metadatos del path
# como 'summary', 'description', 'servers', 'parameters', etc.
HTTP_METHODS = {"get", "post", "put", "delete", "patch", "head", "options", "trace"}


def load_openapi_file(file_path: str) -> dict:
    """
    Carga un archivo OpenAPI 3.x en formato JSON o YAML.

    Args:
        file_path: Ruta al archivo .json, .yaml o .yml

    Returns:
        Diccionario con la spec parseada.

    Raises:
        ValueError: Si el formato no es soportado.
        FileNotFoundError: Si el archivo no existe.
    """
    log.info(f"Cargando archivo: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        if file_path.endswith(".json"):
            data = json.load(f)
        elif file_path.endswith((".yaml", ".yml")):
            data = yaml.safe_load(f)
        else:
            raise ValueError(
                f"Formato no soportado: '{file_path}'. "
                "Usa .json, .yaml o .yml"
            )

    version = data.get("openapi", data.get("swagger", "desconocida"))
    log.info(f"Versión OpenAPI detectada: {version}")
    return data


def extract_endpoints(openapi_data: dict) -> list[dict]:
    """
    Extrae todos los endpoints definidos en la sección 'paths'.

    Filtra claves no-HTTP (summary, description, parameters a nivel de path, etc.)
    para evitar generar endpoints falsos.

    Returns:
        Lista de dicts con keys: path, method, summary, parameters.
    """
    endpoints = []
    paths = openapi_data.get("paths", {})

    if not paths:
        log.warning("La spec no contiene sección 'paths' o está vacía.")
        return endpoints

    for path, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue

        for method, operation in path_item.items():
            # Ignorar claves de metadatos que no son métodos HTTP
            if method.lower() not in HTTP_METHODS:
                continue

            if not isinstance(operation, dict):
                continue

            # Parámetros pueden estar a nivel de path o de operación
            path_level_params = path_item.get("parameters", [])
            op_level_params   = operation.get("parameters", [])

            # Los parámetros de operación sobreescriben los de path si coincide 'name'+'in'
            merged_params = _merge_parameters(path_level_params, op_level_params)

            parsed_params = []
            for param in merged_params:
                if not isinstance(param, dict):
                    continue

                parsed_params.append({
                    "name":     param.get("name", "unnamed"),
                    "in":       param.get("in", "query"),
                    "required": param.get("required", False),
                    "type":     param.get("schema", {}).get("type", "string"),
                    "description": param.get("description", ""),
                })

            endpoints.append({
                "path":       path,
                "method":     method.upper(),
                "summary":    operation.get("summary", "Sin descripción"),
                "parameters": parsed_params,
            })

    log.info(f"Endpoints extraídos: {len(endpoints)}")
    return endpoints


def _merge_parameters(path_params: list, op_params: list) -> list:
    """
    Fusiona parámetros de path-level con los de operación.
    Los de operación tienen prioridad si coinciden en (name, in).
    """
    result = {(p["name"], p["in"]): p for p in path_params if isinstance(p, dict)}
    for p in op_params:
        if isinstance(p, dict):
            result[(p.get("name"), p.get("in"))] = p
    return list(result.values())