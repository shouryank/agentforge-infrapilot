# Security Policy

## Supported Versions

We actively support and patch the latest release version of AgentForge InfraPilot.

| Version | Supported          |
| ------- | ------------------ |
| 2.0.x   | :white_check_mark: |
| < 2.0   | :x:                |

---

## 🔒 Security Design Principles

AgentForge InfraPilot runs telemetry queries and recommends CLI actions on clusters. To maintain strict security boundaries, the project enforces:
1. **Alphanumeric Regex Validations**: All command inputs are validated to block flag hijacking (e.g. leading dashes).
2. **Recursive Secret Scrubbing**: Logs and metrics are recursively scanned to redact passwords, GCP API Keys (`AIzaSy...`), and OAuth tokens (`ya29...`) before updating state files or incident reports.
3. **Tool SSRF Isolation**: Tooling prevents queries directed at loopback addresses or cloud metadata endpoints (`169.254.169.254`).
4. **Independent Execution Gate**: Commands proposed by the LLM are validated directly at the runtime boundary, independent of intermediate state variables.

---

## 🐛 Reporting a Vulnerability

If you discover a security vulnerability, please do **not** open a public issue. Instead, report the vulnerability responsibly by emailing the maintainers at `security-disclosures@example.com`.

Please include:
* A description of the vulnerability and the component affected.
* Step-by-step instructions (or a proof-of-concept script) to reproduce the issue.
* Potential impact.

We aim to acknowledge receipt of your report within 48 hours and provide a resolution timeframe within 7 days.
