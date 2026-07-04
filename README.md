# AgentForge InfraPilot: Multi-Agent AI Infrastructure Copilot for Kubernetes-Hosted LLM Serving

AgentForge InfraPilot is a stateful multi-agent system designed to automate root-cause analysis (RCA), estimate severity, and recommend safe remediations for Kubernetes-hosted vLLM inference services. 

Constructed using the **Google ADK 2.0** agent framework and orchestrated via **LangGraph**, it integrates simulated telemetry tools (MCP-style), a trained **PyTorch Severity Classifier**, **Incident Memory lookup**, and a **Zero-Trust Security Engine** to safely troubleshoot production LLM serving issues.

---

## 💼 Business Impact & Value Proposition

Running large language models (LLMs) in production is expensive. A stuck vLLM pod or mismatched container configuration leads to idle GPU billing, degraded user experience, and lost revenue.

* **Reduces Mean Time to Resolution (MTTR)**: Replaces manual, fragmented command-line diagnostics (GKE, Prometheus, GitHub, Terraform) with a unified, stateful multi-agent investigation that correlates telemetry in seconds.
* **Maximizes GPU Cost Efficiency**: Quickly identifies KV Cache exhaustion, Out-Of-Memory (OOM) situations, and container crash loops, allowing rapid scaling or rollbacks that protect expensive GPU resources.
* **Guarantees Operational Safety**: Employs human-in-the-loop approval alongside a double-checked execution validation gate to ensure auto-remediation commands never run unchecked on production clusters.

---

## 🏗️ System Architecture

The diagnostic workflow is modeled as a stateful Directed Acyclic Graph (DAG) in LangGraph, ensuring deterministic transitions, parallel telemetry collection, and clean fan-in aggregation:

```
                  +--------------------------------+
                  |         User Prompt            |
                  +--------------------------------+
                                  |
                                  v
                  +--------------------------------+
                  |      Security Audit Gate       |
                  +--------------------------------+
                     /                          \
            (Allowed)                            (Blocked)
                   /                              \
                  v                                v
    +-----------------------------------------------+
    |            Coordinator Router Agent           |
    +-----------------------------------------------+
       /     |       |     |     \               \
     K8s   Prom    vLLM   GH    TF      [Incident Memory Agent]
      |      |       |     |     |                |
      v      v       v     v     v                v
    +-----------------------------------------------+
    |            Specialist Investigators           |
    +-----------------------------------------------+
                  \                               /
                   \                             /
                    v                           v
             +-----------------------------------------+
             |            Root Cause Agent             |
             +-----------------------------------------+
                                  |
                                  v
             +-----------------------------------------+
             |         PyTorch Severity Model          |
             |       (Cached & Preloaded Node)         |
             +-----------------------------------------+
                                  |
                                  v
             +-----------------------------------------+
             |         Incident Timeline Agent         |
             +-----------------------------------------+
                                  |
                                  v
             +-----------------------------------------+
             |            Remediation Agent            |
             |        [Strict Execution Gate]          |
             +-----------------------------------------+
                                  |
                                  v
             +-----------------------------------------+
             |              Report Agent               |
             +-----------------------------------------+
                                  |
                                  v
                                [End]
```

---

## 🧠 AI Engineering & Architecture Design

### 1. Hybrid Agent Orchestration
* **LangGraph State Management**: Manages state transitions, parallel investigator fan-outs, and condition-based routing.
* **Google ADK 2.0 Personas**: Downstream agents are defined as modular class instances wrapping instructions, tool boundaries, and local fallback routines, maintaining structured context limits.

### 2. ML-Powered Severity Classification
* **Model**: A 3-layer Multilayer Perceptron (MLP) neural network trained on synthetic telemetry data profiles.
* **Features (7)**: `[latency_p95, error_rate, gpu_mem_utilization, queue_length, pod_restart_count, deployment_recent, terraform_drift_detected]`
* **Optimization**: To prevent disk I/O bottlenecks in request paths, the PyTorch model weights are loaded globally once on application startup (`GLOBAL_CLASSIFIER`) and cached in memory for instant, zero-latency inference.

### 3. Contextual Retrieval & Timeline Synthesis
* **Incident Memory Agent**: Operates in parallel with the investigators, querying a local database to fetch historical matches that guide root cause determination.
* **Incident Timeline Agent**: Analyzes metrics and logs chronologically to reconstruct a timestamped event sequence (`T-20m` to `T-00m`), building operator trust through transparent debugging.

---

## 🛡️ Zero-Trust Security Gates

InfraPilot integrates a defense-in-depth safety engine to ensure the LLM remains bound to safe operations:

1. **Prompt Injection Protection**: An entry gate audits inputs for system instruction overrides and malicious keywords.
2. **Alphanumeric Command Validation**: Allowlist regex patterns in [allowlist.py](file:///d:/KagglexGoogle/AgentForge%20InfraPilot/security/allowlist.py) enforce that all resource parameters start with alphanumeric characters, preventing command flag hijacking (e.g. naming a pod `--force` or `--all`).
3. **Strict Parameter Boundaries**: Restricts scale counts to safe values (`--replicas=[1-9]`) and logs tail parameters to a max of 3 digits to prevent resource exhaustion or log buffer overflows.
4. **Automated Secret Redaction**: A recursive scanner in [base.py](file:///d:/KagglexGoogle/AgentForge%20InfraPilot/agents/base.py) intercepts all agent outputs, scrubbing API keys (`AIzaSy...`), OAuth tokens (`ya29...`), and passwords before they reach the state logs or Markdown reports.
5. **Tool SSRF Isolation**: The vLLM query tool validates URL endpoints, blocking requests targeting link-local cloud metadata endpoints (`169.254.169.254`) to prevent service token theft.
6. **Remediation Execution Gate**: Re-validates recommended commands at the execution boundary, requiring manual human-in-the-loop confirmation before action simulation.

---

## 📈 Testing & Evaluation Suite

We treat evaluation and testing as core engineering requirements:
* **Unit and Integration Tests**: 13 unit tests verifying state transitions, security blocks, allowlists, and tools (run via `pytest`).
* **Automated Evaluation Suite**: 6 end-to-end incident scenarios (run via `evaluation/run_eval.py`). The classifier model and agent nodes achieve **100% block, severity, and root-cause matching accuracies** on standard evaluations.

---

## 🚀 Setup & Running Locally

### 1. Installation
Install the project dependencies:
```bash
pip install -r requirements.txt
```

### 2. Train the PyTorch Model
Generate synthetic telemetry profiles and train the severity classifier:
```bash
python models/train_severity_model.py
```

### 3. Launch FastAPI Server
Start the backend server locally:
```bash
uvicorn app.main:app --reload
```

---

## 🖥️ Interactive Web Dashboard
Open your browser and navigate to:
```
http://localhost:8000/
```
The application features a **glassmorphic dashboard** where you can trigger diagnostic runs, toggle manual remediation approvals, run standard outage scenarios, view JSON logs, and inspect the generated incident reports.

---

## 🚀 Resume Bullets (For Portfolios / Engineering Reviews)
* **Multi-Agent Orchestration**: Designed and built a hybrid LangGraph and Google ADK 2.0 multi-agent copilot that automates Kubernetes, Prometheus, vLLM, and GitHub telemetry correlation to minimize MTTR.
* **Production-Grade Optimization**: Developed and cached a PyTorch MLP neural network to predict incident severity levels (`LOW` to `CRITICAL`), caching model weights globally to eliminate runtime file-read latencies.
* **Resilient Systems Design**: Implemented `tenacity` retry logic with exponential backoff for external API queries, creating a clean graceful degradation fallback to mock files.
* **Security & Observability**: Engineered a zero-trust telemetry pipeline featuring recursive secret log scrubbing, SSRF IP filtering, and alphanumeric allowlist sanitization. Integrated Prometheus metrics and OpenTelemetry consoles to track graph spans.
