"""Core logic for the AI Deployment Assistant DevOps internship project.

The default deployment is simulated for safety. No remote infrastructure is touched.
"""
from datetime import datetime
from collections import defaultdict
import json
import os
import random
import uuid
from pathlib import Path

from risk_model import DeploymentRiskModel

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "environments.json"
HISTORY_PATH = BASE_DIR / "data" / "deployment_history.json"

class DeploymentAssistant:
    def __init__(self):
        self.environments = self._load_json(CONFIG_PATH)
        self.risk_model = DeploymentRiskModel()
        self.history = self._load_json(HISTORY_PATH, default=[])

    @staticmethod
    def _load_json(path, default=None):
        if default is None:
            default = {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    @staticmethod
    def _save_json(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def predict_deployment_risk(self, metrics):
        return self.risk_model.predict(metrics)

    def generate_deployment_plan(self, project, version, environment):
        if environment not in self.environments:
            return {"success": False, "error": "Invalid environment selected."}
        if not project.strip() or not version.strip():
            return {"success": False, "error": "Project name and version are required."}
        env = self.environments[environment]
        return {
            "success": True,
            "plan": {
                "project": project.strip(),
                "version": version.strip(),
                "environment": environment,
                "server": env["server"],
                "replicas": env["replicas"],
                "approval_required": env["approval_required"],
                "rollback_enabled": True,
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "steps": [
                    {"step": 1, "name": "Build", "status": "pending"},
                    {"step": 2, "name": "Run Tests", "status": "pending"},
                    {"step": 3, "name": "Deploy", "status": "pending"},
                    {"step": 4, "name": "Health Check", "status": "pending"},
                    {"step": 5, "name": "Verify", "status": "pending"},
                ],
            },
        }

    def execute_deployment(self, plan, metrics=None):
        metrics = metrics or {}
        risk = self.predict_deployment_risk(metrics)
        deployment_id = uuid.uuid4().hex[:12]
        result = {
            "success": False, "deployment_id": deployment_id,
            "project": plan["project"], "version": plan["version"],
            "environment": plan["environment"], "risk": risk,
            "plan": plan, "timestamp": datetime.now().isoformat(timespec="seconds")
        }

        if plan["approval_required"]:
            result["error"] = "Production requires manual approval. Demo pipeline stopped before deployment."
            result["approval_required"] = True
            self._record(result)
            return result

        if risk["risk_level"] == "HIGH":
            result["error"] = "Deployment blocked because risk is HIGH."
            result["recommendation"] = "Review changes, resolve failed tests, and improve coverage."
            self._record(result)
            return result

        # Build and tests are deterministic demo stages, not real external commands.
        plan["steps"][0]["status"] = "completed"
        result["build"] = {
            "success": True,
            "artifact": f'{plan["project"]}-{plan["version"]}.zip',
            "build_time_sec": round(random.uniform(1.0, 4.0), 1),
        }
        plan["steps"][1]["status"] = "completed" if metrics.get("failed_tests", 0) == 0 else "failed"
        result["tests"] = {
            "success": metrics.get("failed_tests", 0) == 0,
            "failed_tests": int(metrics.get("failed_tests", 0)),
            "coverage": float(metrics.get("coverage", 80)),
        }
        if not result["tests"]["success"]:
            result["error"] = "Tests failed. Deployment was not started."
            self._record(result)
            return result

        # Simulated deployment outcome, adjustable for reliable demo runs.
        deploy_ok = True
        plan["steps"][2]["status"] = "completed" if deploy_ok else "failed"
        if not deploy_ok:
            result["error"] = "Deployment failed."
            result["rollback"] = self.execute_rollback(deployment_id)
            self._record(result)
            return result

        health_ok = True
        plan["steps"][3]["status"] = "completed" if health_ok else "failed"
        if not health_ok:
            result["error"] = "Health check failed."
            result["rollback"] = self.execute_rollback(deployment_id)
            self._record(result)
            return result

        plan["steps"][4]["status"] = "completed"
        result["success"] = True
        result["duration_sec"] = round(
            result["build"]["build_time_sec"] + random.uniform(1.0, 3.0), 1
        )
        result["message"] = "Simulated deployment completed and health check passed."
        self._record(result)
        return result

    def execute_rollback(self, deployment_id):
        return {
            "success": True, "deployment_id": deployment_id,
            "message": "Simulated rollback completed.",
            "rolled_back_to": "previous_stable_version",
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }

    def _record(self, result):
        self.history.append(result)
        self._save_json(HISTORY_PATH, self.history)

    def generate_report(self, result):
        lines = [
            "=" * 62, "AI DEPLOYMENT ASSISTANT — DEPLOYMENT REPORT", "=" * 62,
            f"Deployment ID: {result.get('deployment_id', 'N/A')}",
            f"Project: {result.get('project', 'N/A')}",
            f"Version: {result.get('version', 'N/A')}",
            f"Environment: {result.get('environment', 'N/A')}",
            f"Timestamp: {result.get('timestamp', 'N/A')}",
            f"Status: {'SUCCESS' if result.get('success') else 'NOT DEPLOYED / FAILED'}",
            f"Risk score: {result.get('risk', {}).get('risk_score', 'N/A')}",
            f"Risk level: {result.get('risk', {}).get('risk_level', 'N/A')}",
            f"Message: {result.get('message', result.get('error', 'N/A'))}",
            "", "Pipeline steps:"
        ]
        for step in result.get("plan", {}).get("steps", []):
            lines.append(f"  {step['step']}. {step['name']}: {step['status']}")
        if result.get("rollback"):
            lines += ["", "Rollback:", json.dumps(result["rollback"], indent=2)]
        return "\n".join(lines)

    def get_history(self):
        return [
            {"ID": item.get("deployment_id"), "Project": item.get("project"),
             "Version": item.get("version"), "Environment": item.get("environment"),
             "Status": "Success" if item.get("success") else "Blocked/Failed",
             "Risk": item.get("risk", {}).get("risk_level"),
             "Time": item.get("timestamp")}
            for item in reversed(self.history)
        ]

    def get_statistics(self):
        total = len(self.history)
        success = sum(1 for item in self.history if item.get("success"))
        durations = [item["duration_sec"] for item in self.history if "duration_sec" in item]
        by_env = defaultdict(int)
        for item in self.history:
            by_env[item.get("environment", "unknown")] += 1
        return {
            "total_deployments": total,
            "successful_deployments": success,
            "success_rate": round(success / total * 100, 1) if total else 0.0,
            "average_duration_sec": round(sum(durations) / len(durations), 1) if durations else 0.0,
            "by_environment": dict(by_env),
        }
