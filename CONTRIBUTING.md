# Contributing to AgentForge InfraPilot

Thank you for your interest in contributing to AgentForge InfraPilot! We welcome contributions to help improve this multi-agent infrastructure copilot.

---

## 🛠️ Local Development Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/your-username/agentforge-infrapilot.git
   cd agentforge-infrapilot
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the Neural Classifier**:
   Verify that training runs successfully and creates the weights file:
   ```bash
   python models/train_severity_model.py
   ```

5. **Start the FastAPI Dev Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 🧪 Testing Guidelines

Before submitting any Pull Request, ensure that all test suites pass:

1. **Run Unit Tests**:
   ```bash
   python -m pytest tests/
   ```

2. **Run Evaluation Scenarios**:
   Verify that diagnostics and root-cause accuracy remain at 100%:
   ```bash
   python evaluation/run_eval.py
   ```

---

## 📝 Code Style & Standards

- **Agent Personas**: Follow modular class personas wrapping Google ADK 2.0 instructions. Avoid adding business logic outside agent classes.
- **Security Checkpoints**: Ensure any new tools or commands are added to `security/allowlist.py` and run through the security gates.
- **Telemetry**: Add tracing spans for new LangGraph nodes using OpenTelemetry tracer API.
