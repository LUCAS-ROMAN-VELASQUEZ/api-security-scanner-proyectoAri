from app.parser.openapi_parser import load_openapi_file, extract_endpoints
from app.scanner.request_builder import build_url
from app.scanner.http_client import send_request
from app.checks.auth_check import check_public_endpoint
from app.scanner.fuzzer import generate_fuzz_values
from app.checks.error_check import check_server_error
from app.reporting.report_generator import generate_html_report


if __name__ == "__main__":
    file_path = "samples/petstore.json"
    base_url = "https://petstore3.swagger.io/api/v3"

    data = load_openapi_file(file_path)
    endpoints = extract_endpoints(data)

    findings = []

    for ep in endpoints:
        path_params = {}
        query_params = {}

        # Parámetros normales
        for param in ep["parameters"]:
            if param["in"] == "path":
                path_params[param["name"]] = 1
            elif param["in"] == "query":
                query_params[param["name"]] = "test"

        # Request normal
        final_url = build_url(base_url, ep["path"], path_params, query_params)
        result = send_request(ep["method"], final_url)

        finding = check_public_endpoint(result)
        if finding:
            findings.append(finding)

        print("Endpoint:", ep)
        print("Resultado:", result)
        print("-" * 60)

        
        for param in ep["parameters"]:
            fuzz_values = generate_fuzz_values(param["type"])

            for value in fuzz_values:
                fuzz_path_params = {}
                fuzz_query_params = {}

                if param["in"] == "path":
                    fuzz_path_params[param["name"]] = value
                elif param["in"] == "query":
                    fuzz_query_params[param["name"]] = value

                fuzz_url = build_url(base_url, ep["path"], fuzz_path_params, fuzz_query_params)
                fuzz_result = send_request(ep["method"], fuzz_url)

                print("FUZZ URL:", fuzz_url)
                print("FUZZ STATUS:", fuzz_result.get("status_code"))

                # Check de error 500
                error_finding = check_server_error(fuzz_result)
                if error_finding:
                    findings.append(error_finding)

                print("-" * 30)

   
    print("\n=== RESUMEN DE HALLAZGOS ===")
    for f in findings:
        print(f)
generate_html_report(findings)    