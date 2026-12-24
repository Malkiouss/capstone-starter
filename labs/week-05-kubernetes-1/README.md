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
