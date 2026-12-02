import streamlit as st
import asyncio
import nest_asyncio
import os

nest_asyncio.apply()

# --- Secure Secrets Loading (Works on Cloud and locally) ---
try:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
    os.environ["SERPER_API_KEY"] = st.secrets["SERPER_API_KEY"]
except Exception:
    # If secrets aren't found (e.g., running locally), fall back to environment variables
    pass

from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool
from crewai.tools import tool

@tool("Clinical Workflow Checker")
def check_clinical_workflow(feature_description: str) -> str:
    """Checks if a software feature makes sense for a busy clinical environment."""
    feature = feature_description.lower()
    if "login" in feature or "password" in feature:
        return "CAUTION: Clinicians hate complex logins. Recommend SSO."
    if "data entry" in feature or "manual" in feature:
        return "CRITICAL: Manual data entry causes burnout. Recommend auto-fill."
    return "NO ISSUES: Standard software workflow."

@tool("Medical Security Compliance Checker")
def check_security_compliance(tech_stack: str) -> str:
    """Checks if the proposed tech stack aligns with HIPAA/GDPR."""
    stack = tech_stack.lower()
    if "plain text" in stack or "unencrypted" in stack or "no encryption" in stack:
        return "VIOLATION: Storing patient data without encryption is a HIPAA violation."
    return "UNKNOWN: Must verify if encryption meets HIPAA/GDPR."

search_tool = SerperDevTool()
llm = LLM(model="groq/openai/gpt-oss-120b", temperature=0.2)

cybersecurity_auditor = Agent(
    role="Cybersecurity Auditor", 
    goal="Identify top vulnerabilities.",
    backstory="You are a paranoid security engineer.", 
    tools=[check_security_compliance, search_tool],
    llm=llm, verbose=False, allow_delegation=False, max_tokens=500
)

clinical_analyst = Agent(
    role="Clinical Workflow Analyst", 
    goal="Evaluate usability.",
    backstory="You are a former ER nurse.", 
    tools=[check_clinical_workflow],
    llm=llm, verbose=False, allow_delegation=False, max_tokens=500
)

software_engineer = Agent(
    role="Software Engineer", 
    goal="Propose fixes.",
    backstory="You are a senior backend dev.", 
    tools=[search_tool],
    llm=llm, verbose=False, allow_delegation=False, max_tokens=500
)

supervisor = Agent(
    role="Lead Architect", 
    goal="Oversee QA and write memo.",
    backstory="You are the CTO.", 
    llm=llm, verbose=False, allow_delegation=True, max_tokens=800
)

security_task = Task(
    description="Analyze: {software_idea}. List top 3 security vulnerabilities. Short list.", 
    expected_output="A short bulleted list of security risks.",
    agent=cybersecurity_auditor
)

clinical_task = Task(
    description="Analyze: {software_idea}. List top 3 clinical issues. Short list.", 
    expected_output="A short bulleted list of clinical issues.",
    agent=clinical_analyst
)

engineering_task = Task(
    description="Review: {software_idea}. Propose 1 paragraph architecture fix.", 
    expected_output="A short paragraph proposal.",
    agent=software_engineer
)

report_task = Task(
    description="Review outputs for {software_idea}. Write a concise 'Go/No-Go' memo with 3 sections.", 
    expected_output="A concise Markdown memo.",
    agent=supervisor, 
    markdown=True
)

st.title("🏥 Medical Software QA & Security Auditor")
st.write("Enter a proposed software idea. The Supervisor will deploy specialists to audit it.")

software_idea = st.text_area(
    "Proposed Software Idea", 
    "A new web app for hospitals where nurses manually type in patient vitals and store them in a MySQL database without encryption."
)

if st.button("Run QA Audit"):
    if not software_idea.strip():
        st.warning("Please enter a software idea.")
    else:
        with st.spinner("The Supervisor is delegating tasks... (Takes 1-2 mins)"):
            try:
                crew = Crew(
                    agents=[cybersecurity_auditor, clinical_analyst, software_engineer],
                    tasks=[security_task, clinical_task, engineering_task, report_task],
                    process=Process.hierarchical, 
                    manager_agent=supervisor, 
                    verbose=False
                )
                result = asyncio.run(crew.kickoff_async(inputs={"software_idea": software_idea}))
                st.markdown(result.raw)
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("If this is a rate limit error, please wait 60 seconds and try again.")
