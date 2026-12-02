
# 🏥 Medical Software QA & Security Auditor

An advanced AI multi-agent system that acts as a Quality Assurance board for medical software.

## 🧠 Architecture
This project uses **CrewAI's Hierarchical Process**.
1. **Supervisor (CTO):** Delegates tasks and synthesizes the final memo.
2. **Cybersecurity Auditor:** Checks HIPAA/GDPR compliance.
3. **Clinical Workflow Analyst:** Evaluates clinician usability.
4. **Software Engineer:** Proposes technical architecture fixes.

## 🛠️ Tech Stack
- **CrewAI:** Multi-agent orchestration
- **Groq:** LLM inference
- **Streamlit:** UI

## 🚀 How to Run Locally
1. Install dependencies: `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` and add `GROQ_API_KEY` and `SERPER_API_KEY`.
3. Run: `streamlit run app.py`
