tp/07-terraform
# TP5 — Premier déploiement sur kind

## 1. Objectif

Déployer l'API sur un cluster Kubernetes local, puis savoir diagnostiquer un pod en échec.

## 2. Ce qui existait déjà

- Sur `main` : un Deployment et un Service minimaux.
- Dans la [PR 11](https://github.com/Malkiouss/capstone-starter/pull/11), encore ouverte : sondes, limites et un premier rapport, conservé dans [rapport-initial.md](rapport-initial.md). Ce contenu est repris ici.
- Le cluster `kind-devops`, créé le 23 décembre.

## 3. Ce qui a été fait

- Toutes les ressources vont dans le namespace **`capstone`**, au lieu de `default` : même nom du TP5 au TP12.
- `namespace.yaml` devient `00-namespace.yaml` : `kubectl apply -f k8s/` lit les fichiers par ordre alphabétique, le namespace doit donc venir en premier.
- Tous les exercices ont été rejoués dans un namespace de test `capstone-tp05`, supprimé ensuite. Raison : dans `capstone`, le HPA du TP6 ramènerait les 4 replicas demandés à la main vers 2.

## 4. Commandes pour reproduire

```sh
kind create cluster --name devops          # une seule fois
docker build -t capstone-api:0.1 .
kind load docker-image capstone-api:0.1 --name devops
kubectl config use-context kind-devops

kubectl apply -f k8s/
kubectl -n capstone rollout status deploy/capstone-api
kubectl -n capstone get pods
kubectl -n capstone port-forward svc/capstone-api 8080:80 &
curl -s localhost:8080/health
```

À partir de la branche TP10, `k8s/` contient un `kustomization.yaml` : utiliser alors `kubectl apply -f k8s/00-namespace.yaml && kubectl apply -k k8s`.

## 5. Sorties réelles (24 décembre 2026)

Sortie complète : [evidence/kubectl.txt](evidence/kubectl.txt).

```text
$ kubectl get pods
NAME                            READY   STATUS    RESTARTS   AGE
capstone-api-7bd9c75b68-2mc65   1/1     Running   0          6s
capstone-api-7bd9c75b68-g2wkb   1/1     Running   0          6s
$ curl -s localhost:18085/health
{"status":"ok","service":"capstone-api","version":"1.0.0"}
```

### Compte rendu du diagnostic (5 lignes)

1. **Action** : `kubectl set image deploy/capstone-api api=capstone-api:9.9`, un tag qui n'existe pas.
2. **Symptôme** : `get pods` montre deux nouveaux pods `0/1 ImagePullBackOff` ; trois anciens pods restent `Running`, donc le service continue.
3. **Cause** : `describe pod` indique `Failed to pull image "capstone-api:9.9"` puis `ErrImagePull`. L'image n'est pas dans kind, et le nœud la cherche en vain sur Docker Hub.
4. **Correction** : `kubectl rollout undo deploy/capstone-api`.
5. **Vérification** : `successfully rolled out`, 4 pods sur 4 disponibles avec l'image `0.2`.

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Sur un cluster neuf, le Deployment était appliqué avant son namespace | préfixe `00-` |
| Le HPA contredit `kubectl scale` | exercices faits dans un namespace sans HPA |
| `ErrImagePull` et `ImagePullBackOff` alternent | c'est la même panne : échec du téléchargement, puis attente avant un nouvel essai |

## 7. Réponses aux exercices

**1. Port-forward.** Tunnel entre ma machine et le Service, utile en développement seulement. `/health` répond `ok`.

**2. Quatre replicas.** `kubectl scale --replicas=4` : 4 pods `Running` en quelques secondes.

**3. Supprimer un pod.** Le pod `…-2m589` passe en `Terminating` et `…-7pn4k` est créé aussitôt. Le ReplicaSet compare en permanence le nombre voulu et le nombre réel.

**4. Changer de tag.** `0.1` → `0.2` : mise à jour progressive, les anciens pods partent seulement quand les nouveaux sont prêts.

**5. Exercice IA.** Explication demandée : le Deployment garde N pods identiques, le Service leur donne une adresse stable et les trouve par le label `app: capstone-api`. Erreur introduite exprès : label du modèle de pod changé en `autre`. L'IA prévoit un refus, car le selector ne trouverait plus ses pods. Contrôle réel avec `kubectl apply --dry-run=server` :

```text
The Deployment "capstone-api" is invalid: spec.template.metadata.labels: Invalid value: {"app":"autre"}: `selector` does not match template `labels`
```

**Architecture en deux phrases.** Le plan de contrôle (API server, etcd, scheduler, controller-manager) décide et mémorise l'état voulu. Le nœud (kubelet, containerd) exécute les pods ; avec kind, les deux sont dans un seul conteneur Docker.

## 8. Livrables et barème (/20)

- [x] Manifestes dans `k8s/`
- [ ] Capture de `kubectl get pods` — sortie jointe, **capture d'écran humaine**
- [x] Compte rendu du diagnostic en 5 lignes
- [x] Qualité : étapes reproductibles, commits propres, aucun secret

## 9. Ce qu'il te reste à faire

1. Capturer `kubectl -n capstone get pods`.
2. Fermer la PR 11 après publication de cette branche, qui la remplace. À décider par l'équipe.
=======
# TP 5 — Déploiement Kubernetes avec kind

Ce document consigne les étapes de réalisation, les preuves d'exécution et les exercices du TP 5 du cours "DevOps et IA" (Master IS2IA - ESISA).

---

## 1. Création et Vérification du Cluster `kind`

Création du cluster local `devops` (exécuté via `kind` v0.33.0 dans WSL2 `kali-linux` en raison de la configuration du démon Docker, puis exportation du kubeconfig vers Windows) :
```bash
kind create cluster --name devops
kubectl cluster-info --context kind-devops
kubectl get nodes
```

**Sortie réelle obtenue :**
```text
Kubernetes control plane is running at https://127.0.0.1:44691
CoreDNS is running at https://127.0.0.1:44691/api/v1/namespaces/kube-dns/services/kube-dns:dns/proxy

NAME                   STATUS   ROLES           AGE     VERSION
devops-control-plane   Ready    control-plane   3m23s   v1.37.0
```

[CAPTURE À AJOUTER : Sortie de `kubectl get nodes` montrant le nœud `devops-control-plane` à l'état `Ready`]

---

## 2. Chargement de l'Image Locale dans `kind`

```bash
kind load docker-image capstone-api:0.1 --name devops
```
**Sortie réelle obtenue :**
```text
Image: "capstone-api:0.1" with ID "sha256:46fa4fea43b75e73c88eefe67b97b8d8602f9a221dcbfeaf6ce6b99731b44459" not yet present on node "devops-control-plane", loading...
```

> **Point critique (`ImagePullBackOff`) :** Un cluster `kind` tourne à l'intérieur de son propre conteneur Docker (`devops-control-plane`) avec son propre stockage containerd isolé de l'hôte. **Oublier `kind load docker-image ...` est la cause principale d'erreur `ImagePullBackOff`**, car kubelet tente alors de télécharger l'image locale depuis Docker Hub (`docker.io/library/...`) où elle n'existe pas.

---

## 3. Manifestes Kubernetes (`k8s/deployment.yaml` et `k8s/service.yaml`)

- **`k8s/deployment.yaml`** :
  - `metadata.name: capstone-api`, `replicas: 2`
  - Conteneur `api` avec `image: capstone-api:0.1` (jamais `:latest`), `imagePullPolicy: IfNotPresent`, `containerPort: 8000`
  - `selector.matchLabels` identique à `template.metadata.labels` (`app: capstone-api`)
  - Sondes `readinessProbe` et `livenessProbe` HTTP GET sur `/health` (port 8000)
  - `resources` (`requests: 100m CPU / 128Mi RAM`, `limits: 250m CPU / 256Mi RAM`)
- **`k8s/service.yaml`** :
  - `type: ClusterIP`, `port: 80` → `targetPort: 8000`, sélecteur `app: capstone-api`

### Validation et Déploiement
```bash
kubectl apply --dry-run=client -f k8s/
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deploy/capstone-api --timeout=90s
kubectl get deploy,pods,svc -l app=capstone-api
```
*(Note : `k8s/rbac-agent.yaml` cible le namespace `capstone` prévu pour le TP 9 ; il est validé en dry-run client, tandis que l'application directe du TP 5 cible `deployment.yaml` et `service.yaml` dans `default`.)*

**Sortie réelle obtenue :**
```text
deployment.apps/capstone-api created (dry run)
serviceaccount/ops-agent created (dry run)
role.rbac.authorization.k8s.io/ops-agent-readonly created (dry run)
rolebinding.rbac.authorization.k8s.io/ops-agent-readonly created (dry run)
service/capstone-api created (dry run)
deployment.apps/capstone-api created
service/capstone-api created
Waiting for deployment "capstone-api" rollout to finish: 0 of 2 updated replicas are available...
Waiting for deployment "capstone-api" rollout to finish: 1 of 2 updated replicas are available...
deployment "capstone-api" successfully rolled out
NAME                           READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/capstone-api   2/2     2            2           8s

NAME                                READY   STATUS    RESTARTS   AGE
pod/capstone-api-7bd9c75b68-8sg4c   1/1     Running   0          8s
pod/capstone-api-7bd9c75b68-c8qgd   1/1     Running   0          8s

NAME                   TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
service/capstone-api   ClusterIP   10.96.108.30   <none>        80/TCP    8s
```

### Test via `port-forward`
```bash
kubectl port-forward svc/capstone-api 8080:80 &
curl -s http://localhost:8080/health
```
**Réponse obtenue :**
```json
{"status":"ok","service":"capstone-api","version":"1.0.0"}
```

[CAPTURE À AJOUTER : Réponse `curl http://localhost:8080/health` et `kubectl get pods` à l'état `Running`]

---

## 4. Panne Volontaire (`capstone-api:9.9`), Diagnostic et Rollback

### 4.1 Injection de l'anomalie et collecte des traces
```bash
kubectl set image deploy/capstone-api api=capstone-api:9.9
kubectl get pods -l app=capstone-api
kubectl describe pod capstone-api-6d6847d79f-8k5w9
kubectl get events --sort-by=.lastTimestamp | tail -n 12
kubectl logs capstone-api-6d6847d79f-8k5w9
```

**Extraits réels obtenus :**
```text
NAME                            READY   STATUS             RESTARTS   AGE
capstone-api-6d6847d79f-8k5w9   0/1     ImagePullBackOff   0          15s
capstone-api-7bd9c75b68-8sg4c   1/1     Running            0          60s
capstone-api-7bd9c75b68-c8qgd   1/1     Running            0          60s
```
```text
Events (describe pod):
  Warning  Failed   36s (x4 over 2m2s)  kubelet  Failed to pull image "capstone-api:9.9": failed to pull and unpack image "docker.io/library/capstone-api:9.9": failed to resolve reference "docker.io/library/capstone-api:9.9": pull access denied, repository does not exist or may require authorization
  Warning  Failed   11s (x6 over 2m2s)  kubelet  Error: ImagePullBackOff

kubectl logs:
Error from server (BadRequest): container "api" in pod "capstone-api-6d6847d79f-8k5w9" is waiting to start: trying and failing to pull image
```

### 4.2 Rapport de diagnostic en 5 lignes
1. **Symptôme** : Le nouveau pod `capstone-api-6d6847d79f-8k5w9` reste bloqué en `0/1 ImagePullBackOff`, bloquant la fin du rollout (les 2 anciens pods restent actifs).
2. **Preuve** : `kubectl describe pod` et `kubectl get events` rapportent `Failed to pull image "capstone-api:9.9" ... pull access denied, repository does not exist` et `kubectl logs` confirme que le conteneur n'a pas démarré.
3. **Cause racine** : Le tag `capstone-api:9.9` n'existe ni dans le cache du nœud `devops-control-plane`, ni sur Docker Hub (`docker.io/library/capstone-api:9.9`).
4. **Correction** : Retour à la révision stable précédente via `kubectl rollout undo deploy/capstone-api`.
5. **Vérification** : `kubectl rollout status deploy/capstone-api` renvoie `deployment "capstone-api" successfully rolled out` avec 2/2 pods `Running` en image `0.1`.

### 4.3 Retour arrière (`rollout undo`)
```bash
kubectl rollout undo deploy/capstone-api
kubectl rollout status deploy/capstone-api --timeout=90s
kubectl get pods -l app=capstone-api
```
**Sortie réelle obtenue :**
```text
deployment.apps/capstone-api rolled back
deployment "capstone-api" successfully rolled out
NAME                            READY   STATUS        RESTARTS   AGE
capstone-api-6d6847d79f-8k5w9   0/1     Terminating   0          2m13s
capstone-api-7bd9c75b68-8sg4c   1/1     Running       0          2m58s
capstone-api-7bd9c75b68-c8qgd   1/1     Running       0          2m58s
```

---

## 5. Exercices Pratiques : Scaling, Auto-réparation et Mise à jour `0.2`

### 5.1 Mise à l'échelle à 4 réplicas et suppression d'un Pod
```bash
kubectl scale deploy/capstone-api --replicas=4
kubectl rollout status deploy/capstone-api --timeout=90s
kubectl get pods -l app=capstone-api
kubectl delete pod capstone-api-7bd9c75b68-8sg4c
kubectl rollout status deploy/capstone-api --timeout=90s
kubectl get pods -l app=capstone-api
```
**Sortie réelle obtenue :**
```text
deployment.apps/capstone-api scaled
deployment "capstone-api" successfully rolled out
NAME                            READY   STATUS    RESTARTS   AGE
capstone-api-7bd9c75b68-8sg4c   1/1     Running   0          3m40s
capstone-api-7bd9c75b68-c8qgd   1/1     Running   0          3m40s
capstone-api-7bd9c75b68-d7952   1/1     Running   0          8s
capstone-api-7bd9c75b68-mg2gh   1/1     Running   0          8s

pod "capstone-api-7bd9c75b68-8sg4c" deleted from default namespace
deployment "capstone-api" successfully rolled out
NAME                            READY   STATUS    RESTARTS   AGE
capstone-api-7bd9c75b68-c8qgd   1/1     Running   0          3m47s
capstone-api-7bd9c75b68-d7952   1/1     Running   0          15s
capstone-api-7bd9c75b68-mg2gh   1/1     Running   0          15s
capstone-api-7bd9c75b68-vn9bm   1/1     Running   0          7s
```
*Constat :* Dès la suppression de `...-8sg4c`, le ReplicaSet a recréé automatiquement le pod de remplacement `...-vn9bm` pour maintenir les 4 réplicas souhaités.

### 5.2 Build `0.2`, `kind load` et Rolling Update
```bash
docker build -t capstone-api:0.2 .
kind load docker-image capstone-api:0.2 --name devops
kubectl set image deploy/capstone-api api=capstone-api:0.2
kubectl rollout status deploy/capstone-api --timeout=90s
kubectl get pods -l app=capstone-api -o wide
```
**Sortie réelle obtenue :**
```text
deployment.apps/capstone-api image updated
Waiting for deployment "capstone-api" rollout to finish: 2 out of 4 new replicas have been updated...
Waiting for deployment "capstone-api" rollout to finish: 3 out of 4 new replicas have been updated...
Waiting for deployment "capstone-api" rollout to finish: 1 old replicas are pending termination...
deployment "capstone-api" successfully rolled out
NAME                            READY   STATUS        RESTARTS   AGE     IP            NODE
capstone-api-7bd9c75b68-c8qgd   1/1     Terminating   0          4m51s   10.244.0.5    devops-control-plane
capstone-api-8594bb89d5-5b7zw   1/1     Running       0          14s     10.244.0.12   devops-control-plane
capstone-api-8594bb89d5-7zbkh   1/1     Running       0          7s      10.244.0.14   devops-control-plane
capstone-api-8594bb89d5-hwrqr   1/1     Running       0          14s     10.244.0.11   devops-control-plane
capstone-api-8594bb89d5-qxg4h   1/1     Running       0          7s      10.244.0.13   devops-control-plane
```

---

## 6. Exercice IA : Explication de Manifeste et Détection d'Erreur de Sélecteur

### 6.1 Explication générée par l'IA sur `k8s/deployment.yaml` et `k8s/service.yaml`
- Le `Deployment` maintient 2 réplicas du conteneur `api` (`capstone-api:0.1`, port `8000`) avec des bornes CPU/RAM (`requests` / `limits`) pour éviter qu'un pod sature le nœud.
- La `readinessProbe` retire un pod des endpoints du Service s'il ne répond plus `200 OK` sur `/health`, tandis que la `livenessProbe` le redémarre s'il reste bloqué.
- Le `Service` `ClusterIP` expose un point d'entrée virtuel interne stable sur le port `80` qui répartit le trafic vers le port `8000` de tous les pods portant le label `app: capstone-api`.

### 6.2 Injection d'un mismatch `selector` / `template.labels` (copie temporaire)
Modification sur copie temporaire : `selector.matchLabels.app: capstone-api` vs `template.metadata.labels.app: capstone-mismatch`.

**Diagnostic de l'IA :**
> Le champ `spec.selector.matchLabels` (`app: capstone-api`) ne correspond plus à `spec.template.metadata.labels` (`app: capstone-mismatch`). L'API Kubernetes refuse ce Deployment car le ReplicaSet créé ne pourrait jamais sélectionner ni gérer les pods qu'il instancie.

**Vérification réelle avec `kubectl apply --dry-run=server` :**
```text
The Deployment "capstone-api" is invalid: spec.template.metadata.labels: Invalid value: {"app":"capstone-mismatch"}: `selector` does not match template `labels`
```

**Évaluation de la réponse de l'IA :** **5/5 (Exacte et complète)** — l'IA a identifié immédiatement le champ exact fautif (`spec.template.metadata.labels`) et la raison fonctionnelle pour laquelle le contrôleur refuse l'incohérence.

---

## 7. Nettoyage de Fin de TP

Suppression des ressources applicatives déployées tout en conservant le cluster `kind` (`devops`) pour les TPs suivants :
```bash
kubectl delete -f k8s/deployment.yaml -f k8s/service.yaml
kubectl get pods
kind get clusters
```
**Sortie réelle obtenue :**
```text
deployment.apps "capstone-api" deleted from default namespace
service "capstone-api" deleted from default namespace
devops
```

---

## 8. Pièges fréquents / Erreurs et Solutions

| Erreur / Symptôme | Cause racine | Solution |
|---|---|---|
| `ImagePullBackOff` sur une image taguée localement (`capstone-api:0.1`) | Image non chargée dans le nœud `kind`, ou `imagePullPolicy: Always` (implicite avec `:latest`). | Toujours exécuter `kind load docker-image <image>:<tag> --name devops`, fixer un tag explicite et mettre `imagePullPolicy: IfNotPresent`. |
| `kubectl` dans WSL introuvable (`command not found`) alors que `kind` tourne dans WSL | `kind` est installé dans WSL et `kubectl` sur Windows. | Exporter le kubeconfig (`kind get kubeconfig --name devops > ~/.kube/config` sous Windows) pour piloter le cluster avec `kubectl` Windows. |
| `Deployment is invalid: selector does not match template labels` | Divergence entre `spec.selector.matchLabels` et `spec.template.metadata.labels`. | Aligner strictement les labels du template avec le sélecteur du Deployment (et du Service). |
| `Service` sans endpoints (`kubectl get endpoints` vide) | `spec.selector` du Service différent des labels des Pods, ou `readinessProbe` en échec. | Vérifier `kubectl describe svc capstone-api`, les labels des pods (`--show-labels`) et le bon fonctionnement de `/health`. |

