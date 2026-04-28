"""
Generador del reporte HTML de hallazgos de seguridad.
"""

import logging
import os
from datetime import datetime

from jinja2 import Environment, FileSystemLoader, select_autoescape

log = logging.getLogger(__name__)


def generate_html_report(findings: list, output_path: str = "reports/report.html") -> None:
    """
    Genera un reporte HTML con todos los hallazgos del escaneo.

    Args:
        findings:    Lista de dicts con los hallazgos del scanner.
        output_path: Ruta donde guardar el reporte.
    """
    env = Environment(
        loader=FileSystemLoader("app/reporting"),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("report_template.html")

    high = sum(1 for f in findings if f.get("severity") == "High")
    medium = sum(1 for f in findings if f.get("severity") == "Medium")
    low = sum(1 for f in findings if f.get("severity") == "Low")

    # Calcular puntuación de riesgo simple (0–100)
    risk_score = min(100, high * 20 + medium * 8 + low * 2)

    # Calcular nivel de riesgo y clase CSS
    if risk_score >= 70:
        risk_level = "High"
        risk_class = "high"
    elif risk_score >= 35:
        risk_level = "Medium"
        risk_class = "medium"
    else:
        risk_level = "Low"
        risk_class = "low"

    html = template.render(
        findings=findings,
        high=high,
        medium=medium,
        low=low,
        total=len(findings),
        risk_score=risk_score,
        risk_level=risk_level,
        risk_class=risk_class,
        scan_date=datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
    )

    os.makedirs(os.path.dirname(output_path) or "reports", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    log.info(f"Reporte generado: {output_path}")
    print(f"\n  ✔  Reporte guardado en: {output_path}\n")