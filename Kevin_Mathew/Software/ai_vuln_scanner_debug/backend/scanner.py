import requests
from urllib.parse import urljoin, urlparse
from sslyze import (
    ServerNetworkLocation,
    ServerScanRequest,
    Scanner,
    ServerScanStatusEnum,
    ScanCommandAttemptStatusEnum,
)

# Create a session that ignores environment proxies (e.g., ZAP)
session = requests.Session()
session.trust_env = False
# 1) SECURITY HEADERS -------------------------------------------------------
def scan_security_headers(target: str) -> list[dict]:
    """
    Check for missing common security headers.
    """
    try:
        response = session.get(target, timeout=15)
    except requests.RequestException as e:
        return [{
            "name": "Header Scan Error",
            "risk": "High",
            "description": f"Could not fetch URL: {e}",
            "solution": "Ensure the target is reachable over HTTP/S",
        }]

    headers = response.headers
    findings = []
    required = {
        "content-security-policy":    "CSP missing",
        "strict-transport-security":  "HSTS missing",
        "x-frame-options":            "X-Frame-Options missing",
        "x-content-type-options":     "X-Content-Type-Options missing",
        "referrer-policy":            "Referrer-Policy missing",
    }
    for hdr, msg in required.items():
        if hdr not in headers:
            findings.append({
                "name":        msg,
                "risk":        "Low",
                "description": f"Response missing header: {hdr}",
                "solution":    f"Configure the '{hdr}' header appropriately",
            })
    print('hello world!', findings)
    return findings

# 2) TLS SCAN via SSLyze ----------------------------------------------------
def scan_tls(target: str) -> list[dict]:
    """
    Perform a TLS handshake and check for deprecated protocol support (e.g., TLS1.0).
    """
    parsed = urlparse(target)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 80)

    # Build and queue the scan
    location = ServerNetworkLocation(hostname=host, port=port)
    scan_req = ServerScanRequest(server_location=location)
    scanner = Scanner()
    scanner.queue_scans([scan_req])

    findings = []
    for result in scanner.get_results():
        # Connectivity errors
        if result.scan_status == ServerScanStatusEnum.ERROR_NO_CONNECTIVITY:
            findings.append({
                "name":        "TLS Connectivity Error",
                "risk":        "High",
                "description": f"Could not connect: {result.connectivity_error_trace}",
                "solution":    "Ensure the target supports TLS and is reachable",
            })
            continue

        # Check for TLS 1.0 support
        tls10 = result.scan_result.tls_1_0_cipher_suites
        if (tls10.status == ScanCommandAttemptStatusEnum.COMPLETED
                and tls10.result.accepted_cipher_suites):
            findings.append({
                "name":        "TLS 1.0 supported",
                "risk":        "Medium",
                "description": "Server supports deprecated TLS 1.0",
                "solution":    "Disable TLS 1.0; allow only TLS 1.2 and above",
            })
    return findings

# 3) BASIC INJECTION TESTS ---------------------------------------------------
INJECTION_TESTS = [
    {"param": "q",  "payload": "<script>alert(1)</script>", "name": "Reflected XSS"},
    {"param": "id", "payload": "' OR '1'='1",            "name": "SQL Injection"},
]

def scan_injections(target: str) -> list[dict]:
    """
    Perform simple parameter-based injection tests.
    """
    findings = []
    for test in INJECTION_TESTS:
        sep = '&' if '?' in target else '?'
        test_url = f"{target}{sep}{test['param']}={test['payload']}"
        try:
            resp = session.get(test_url, timeout=10)
            if test['payload'] in resp.text:
                findings.append({
                    "name":        test['name'],
                    "risk":        "High" if 'SQL' in test['name'] else "Medium",
                    "description": f"Payload reflected in response at {test['param']}",
                    "solution":    "Validate and encode user input; use parameterized queries",
                })
        except requests.RequestException:
            continue
    return findings

# 4) DIRECTORY FUZZING (TINY WORDLIST) ---------------------------------------
COMMON_PATHS = ["admin", "login", "uploads", "config.php"]

def scan_directories(target: str) -> list[dict]:
    """
    Check for accessible common directories/endpoints.
    """
    findings = []
    for path in COMMON_PATHS:
        url = urljoin(target.rstrip('/') + '/', path)
        try:
            resp = session.get(url, timeout=8)
            if resp.status_code == 200:
                findings.append({
                    "name":        "Exposed directory",
                    "risk":        "Medium",
                    "description": f"Accessible path found: {url}",
                    "solution":    "Remove or secure this endpoint",
                })
        except requests.RequestException:
            continue
    return findings

# COMPOSITE RUN_SCAN --------------------------------------------------------
def run_scan(target: str) -> list[dict]:
    """
    Run all scan modules and aggregate findings.
    """
    all_findings = []
    print("here")
    all_findings.extend(scan_security_headers(target))
    all_findings.extend(scan_tls(target))
    all_findings.extend(scan_injections(target))
    all_findings.extend(scan_directories(target))
    print(all_findings)
    return all_findings
