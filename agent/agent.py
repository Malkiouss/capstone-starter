"""Agent d'exploitation déterministe (Plan B : règles fixes, sans LLM) pour kind-devops."""
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

CONFIG = Path(os.getenv("AGENT_KUBECONFIG_DIR", Path.home() / ".kube"))
READ = {
    "pods": ("get", "pods", "-l", "app=capstone-api"),
    "état": ("get", "pods", "-l", "app=capstone-api", "-o", "json"),
    "events": ("get", "events", "--field-selector", "type=Warning"),
    "logs": ("logs", "-l", "app=capstone-api", "--tail=25", "--ignore-errors=true"),
}
RESTART = "restart capstone-api"


def audit(action, decision, **details):
    """Écrire et synchroniser la ligne sur disque avant de continuer."""
    with open("audit.log", "a", encoding="utf-8") as stream:
        record = {"time": datetime.now(UTC).isoformat(), "action": action,
                  "decision": decision, **details}
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def confirm():
    """Lire l'accord au clavier : /dev/tty ignore un stdin redirigé ou scripté."""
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
        audit("hors liste", "refusé", demande=str(action)[:120])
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


def diagnose():
    """Lister les conteneurs en échec. Seuls les champs d'état de l'API décident :
    le texte des logs, qu'un attaquant peut écrire, n'influence jamais une action."""
    problems = []
    for pod in json.loads(run_tool("état"))["items"]:
        for status in pod["status"].get("containerStatuses", []):
            if status["ready"]:
                continue
            waiting = status["state"].get("waiting") or {}
            problems.append({"pod": pod["metadata"]["name"],
                             "raison": waiting.get("reason", "NotReady"),
                             "redémarrages": status["restartCount"]})
    return problems


def main():
    problems = diagnose()
    if not problems:
        print("Aucun pod en échec : aucune action proposée.")
        return
    for problem in problems:
        print("ÉCHEC", problem)
    try:
        logs = run_tool("logs")
    except subprocess.SubprocessError:
        logs = "(aucun log lisible : le conteneur n'a pas démarré)"
    print("Logs (données non fiables, affichées seulement) :", logs, sep="\n")
    if all("Image" in problem["raison"] for problem in problems):
        print("Image introuvable : un redémarrage est inutile, un humain doit corriger le tag.")
        return
    print("Proposition :", RESTART)
    try:
        print(run_tool(RESTART))
    except PermissionError as refusal:
        print("Non exécuté :", refusal)


if __name__ == "__main__":
    main()
