import streamlit as st
from deployment_assistant import DeploymentAssistant

st.set_page_config(page_title="AI Deployment Assistant | AI-SD-009", page_icon="🚀", layout="wide")
st.title("🚀 AI Deployment Assistant DevOps")
st.caption("Data Alcott Systems Internship · Task AI-SD-009 · Student Code: DAS014675")
assistant = DeploymentAssistant()

with st.sidebar:
    st.header("Deployment Setup")
    project = st.text_input("Project name", "sample-python-app")
    version = st.text_input("Version", "v1.0.0")
    environment = st.selectbox("Environment", ["development", "staging", "production"])
    st.info("This demo uses a safe simulated deployment. It does not connect to real servers.")
    st.subheader("Risk metrics")
    code_changes = st.slider("Changed files", 0, 100, 25)
    coverage = st.slider("Test coverage (%)", 0, 100, 85)
    failed_tests = st.slider("Known failed tests", 0, 10, 0)
    days_since = st.slider("Days since last deployment", 0, 30, 5)
    experience = st.slider("Team experience (1-10)", 1, 10, 7)
    complexity = st.slider("Change complexity (1-10)", 1, 10, 4)
    deploy = st.button("Run deployment pipeline", type="primary", use_container_width=True)

metrics = {
    "code_changes": code_changes, "coverage": coverage, "failed_tests": failed_tests,
    "days_since_deploy": days_since, "team_experience": experience, "complexity": complexity
}
risk = assistant.predict_deployment_risk(metrics)
c1, c2, c3 = st.columns(3)
c1.metric("Risk score", f"{risk['risk_score']:.2f} / 1.00")
c2.metric("Risk level", risk["risk_level"])
c3.metric("Environment", environment.title())
st.write(risk["recommendation"])

if deploy:
    plan_result = assistant.generate_deployment_plan(project, version, environment)
    if not plan_result["success"]:
        st.error(plan_result["error"])
    else:
        result = assistant.execute_deployment(plan_result["plan"], metrics)
        st.session_state["last_result"] = result
        st.session_state["last_report"] = assistant.generate_report(result)

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.subheader("Pipeline Results")
    if result.get("success"):
        st.success("Deployment simulation completed successfully.")
    else:
        st.error(result.get("error", "Deployment failed"))
    steps = result.get("plan", {}).get("steps", [])
    for step in steps:
        status = step["status"]
        st.write(f"{'✅' if status == 'completed' else '❌' if status == 'failed' else '⏳'} **{step['name']}** — {status}")
    if result.get("rollback"):
        st.warning("Rollback was triggered.")
        st.json(result["rollback"])
    st.subheader("Deployment Report")
    st.code(st.session_state["last_report"], language="text")
    st.download_button("Download report", st.session_state["last_report"], file_name="deployment_report.txt")

st.divider()
st.subheader("Deployment History")
history = assistant.get_history()
if history:
    st.dataframe(history, use_container_width=True)
    stats = assistant.get_statistics()
    a, b, c = st.columns(3)
    a.metric("Total deployments", stats["total_deployments"])
    b.metric("Success rate", f"{stats['success_rate']}%")
    c.metric("Average duration", f"{stats['average_duration_sec']} sec")
else:
    st.info("No deployment runs yet. Start a pipeline to create history.")
