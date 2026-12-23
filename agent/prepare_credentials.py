"""Depuis kind-devops, écrire deux kubeconfigs temporaires à privilèges limités."""
import json
import os
import subprocess
from pathlib import Path

if __name__ == "__main__":
    kubectl = ["kubectl", "--context", "kind-devops"]
    view = json.loads(subprocess.check_output(
        [*kubectl, "config", "view", "--minify", "--flatten", "--raw", "-o", "json"]
    ))
    for name in ("ops-agent", "ops-restart"):
        path = Path.home() / ".kube" / f"capstone-{name}.yaml"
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
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
            json.dump(config, stream)
