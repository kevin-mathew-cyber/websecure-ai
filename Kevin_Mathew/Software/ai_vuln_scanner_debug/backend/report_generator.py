from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_pdf_report(target_url, findings):
    filename = f"./reports/report_{target_url.replace('://','_').replace('/','_')}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, f"Vulnerability Report for {target_url}")
    c.setFont("Helvetica", 12)
    y -= 30
    for f in findings:
        c.drawString(50, y, f"- {f['name']} (Risk: {f['risk']})")
        y -= 15
        for line in f['analysis'].split('\n'):
            c.drawString(70, y, line)
            y -= 12
        y -= 10
        if y < 100:
            c.showPage()
            y = height - 50
    c.save()
    print(os.path.abspath(filename))
    return os.path.abspath(filename)

# findings = [{'name': 'SQL Injection', 'risk': 'High', 'description': 'Payload reflected in response at id', 'solution': 'Validate and encode user input; use parameterized queries', 'analysis': '\\boxed{\n```json\n{\n    "classification": "A03 Injection",\n    "mitigation": "1. Use prepared statements with parameterized queries. 2. Implement input validation and sanitization. 3. Use ORM frameworks. 4. Employ a Web Application Firewall (WAF). 5. Regularly update database software."\n}\n```}'}, {'name': 'Exposed directory', 'risk': 'Medium', 'description': 'Accessible path found: https://www.keralatourism.org/admin', 'solution': 'Remove or secure this endpoint', 'analysis': '\\boxed{\n**Category:** A05:2021 — Security Misconfigurations\n**Mitigation Strategy:**\n1. Restrict access to the `/admin` directory to authorized users with proper authentication and authorization.\n2. Implement robust access control checks and consider IP whitelisting if necessary.\n3. Ensure sensitive directories are not exposed to the internet unless necessary.\n}'}, {'name': 'Exposed directory', 'risk': 'Medium', 'description': 'Accessible path found: https://www.keralatourism.org/config.php', 'solution': 'Remove or secure this endpoint', 'analysis': '\\boxed{\n"Classification": "A05:2021 - Security Misconfiguration",\n"Mitigation Strategy": "1. Restrict access to config.php via server configuration (e.g., .htaccess). 2. Store sensitive data outside the web root. 3. Perform regular vulnerability assessments."\n}'}]
# generate_pdf_report("target_url.com", findings)