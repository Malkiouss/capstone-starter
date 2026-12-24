"""Depuis kind-devops, écrire (ou renouveler) des kubeconfigs d'une heure à privilèges limités.

Usage : python agent/prepare_credentials.py [ops-agent] [ops-restart]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    kubectl = ["kubectl", "--context", "kind-devops"]
    view = json.loads(subprocess.check_output(
        [*kubectl, "config", "view", "--minify", "--flatten", "--raw", "-o", "json"]
    ))
    folder = Path(os.getenv("AGENT_KUBECONFIG_DIR", Path.home() / ".kube"))
    names = ("ops-agent", "ops-restart")
    for name in sys.argv[1:] or names:
        if name not in names:
            raise SystemExit(f"compte inconnu : {name}")
        path = folder / f"capstone-{name}.yaml"
        token = subprocess.check_output([
            *kubectl, "-n", "capstone", "create", "token", name, "--duration=1h"
        ], text=True).strip()
        config = {
            "apiVersion": "v1", "kind": "Config",
            "clusters": view["clusters"],
            "users": [{"name": name, "user": {"token": token}}],
            "contexts": [{"name": "kind-devops", "context": {
                "cluster": view["clusters"][0]["name"], "user": name, "namespace": "capstone"
            }}],
            "current-context": "kind-devops",
        }
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as stream:
            json.dump(config, stream)
