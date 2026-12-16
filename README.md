# Automated Application Security Testing Pipeline

## Overview

This project demonstrates the integration of Static Application Security Testing (SAST) and Dynamic Application Security Testing (DAST) into a CI/CD pipeline using GitHub Actions, Semgrep and OWASP ZAP. A deliberately vulnerable Python Flask application was used to validate automated vulnerability detection, remediation and security quality gates.

## Pipeline Architecture

The workflow runs two security jobs in parallel on temporary GitHub-hosted runners:

- **SAST:** Semgrep analyses application source code for insecure coding patterns.
- **DAST:** The workflow starts Flask on localhost, verifies application readiness and runs OWASP ZAP in a Docker container. The JSON report is evaluated against a security policy, and the application is stopped after testing.

Scan reports and application logs are uploaded as workflow artifacts, including when security checks fail. No public hosting or persistent test infrastructure is required.

## Security Findings and Remediation

| Vulnerability / weakness | Remediation |
|---|---|
| SQL injection | Parameterised SQLite queries |
| Reflected cross-site scripting (XSS) | Jinja HTML templates with automatic output escaping |
| Hardcoded secret and unnecessary session management | Removed unused session functionality and embedded secret |
| Debug mode and verbose error responses | Disabled debug mode; logged errors internally |
| Missing HTTP security headers | Added CSP, anti-clickjacking, MIME-sniffing, cross-origin and permissions policies |

## Finding Triage and Security Gates

During remediation, Semgrep raised a low-confidence template injection warning against static calls to `render_template_string()`. The implementation was refactored to use dedicated HTML templates via `render_template()`, rather than suppressing the rule.

ZAP also reported a potential file inclusion issue on the greeting endpoint. The finding was assessed as a likely false positive because the endpoint uses a fixed template filename and reflects the supplied name as escaped text; the report contained no disclosed source code. A scoped exception in the DAST quality gate allows this known finding to be handled separately from other alerts. Low-severity development-server version disclosure and informational findings remain visible for review.

The pipeline applies scanner exit-code enforcement for SAST and a report-based DAST gate intended to block non-excepted medium- and high-severity findings while retaining lower-severity findings for review.

## Results

| Workflow run | Commit | SAST | DAST | Duration | Artifacts |
|---|---|---|---|---|---|
| Initial vulnerable build (#1) | `5e5af38` | Failed | Failed | 2m 25s | 3 |
| Remediated build (#4) | `5948d6a` | Passed | Passed | 2m 15s | 3 |

### Before remediation

![Failed security pipeline](images/failed-pipeline.png)

*Figure 1: Both automated security jobs failed on the initial vulnerable implementation (CICD was run on the vulnerable app_vulnerable.py).*

### After remediation

![Successful security pipeline](images/successful-pipeline.png)

*Figure 2: Both automated security jobs passed following application remediation and security gate refinement (CICD was run on the secure app.py).*

## Key Takeaways

- SAST and DAST complement one another by assessing source code and runtime behaviour.
- Automated security checks can prevent code from progressing when blocking findings are detected.
- Scanner findings require contextual analysis; false positives and accepted risks should be documented, not indiscriminately suppressed.
- Passing automated security checks does not guarantee that an application is vulnerability-free.
