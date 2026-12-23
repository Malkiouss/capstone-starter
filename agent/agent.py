"""Agent déterministe pour le cluster kind du cours."""
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

CONFIG = Path.home() / ".kube"
READ = {
    "pods": ("get", "pods", "-l", "app=capstone-api"),
    "events": ("get", "events", "--field-selector", "type=Warning"),
    "logs": ("logs", "-l", "app=capstone-api", "--tail=25"),
}
RESTART = "restart capstone-api"


def audit(action, decision):
    with open("audit.log", "a", encoding="utf-8") as stream:
        record = {"time": datetime.now(UTC).isoformat(), "action": action,
                  "decision": decision}
        stream.write(json.dumps(record) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def confirm():
    try:
        with open("/dev/tty", "w") as terminal, open("/dev/tty", "r") as keyboard:
            terminal.write("Pour redémarrer capstone-api dans capstone, saisir REDÉMARRER : ")
            terminal.flush()
            return keyboard.readline().strip() == "REDÉMARRER"
    except OSError:
        return False


def run_tool(action):
    if action in READ:
        args = READ[action]
        identity = "ops-agent"
    elif action == RESTART:
        audit(action, "proposé")
        if not confirm():
            audit(action, "refus humain ou terminal indisponible")
            raise PermissionError("redémarrage refusé")
        identity = "ops-restart"
        args = ("rollout", "restart", "deployment/capstone-api")
    else:
        audit("hors liste", "refusé")
        raise PermissionError("action hors liste")
    audit(action, "autorisé")
    try:
        result = subprocess.run(
            ["kubectl", "--kubeconfig", str(CONFIG / f"capstone-{identity}.yaml"),
             "--context", "kind-devops", "-n", "capstone", *args],
            check=True, capture_output=True, text=True, timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        audit(action, "échec")
        raise
    audit(action, "exécuté")
    return result.stdout


if __name__ == "__main__":
    print(run_tool("pods"))
    print(run_tool("events"))
    if input("Proposer un redémarrage ? [oui/non] ").strip() == "oui":
        run_tool(RESTART)
