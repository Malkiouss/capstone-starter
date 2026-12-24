# TP6 — Configuration, sondes et HPA

## 1. Objectif

Sortir la configuration du code, dire à Kubernetes comment vérifier la santé de l'API, adapter le nombre de pods à la charge, puis emballer le tout avec Helm.

## 2. Ce qui existait déjà

- Sondes et limites, venues de la PR 11.
- Sur la branche `tp/06` : ConfigMap, HPA et un premier chart Helm.
- À corriger : Secret vide, chart presque sans réglages, nombre de replicas défini à la fois par le Deployment et par le HPA.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| Secret avec une valeur **factice** (`DEMO_VALUE`) | un Secret vide ne prouve pas que l'injection marche |
| Champ `replicas` retiré du Deployment (manifeste et chart) | sinon chaque `kubectl apply` ou `helm upgrade` écrase le choix du HPA |
| `values.yaml` : image, ressources, autoscaling, `stage` | on configure sans toucher aux templates |
| Exercices rejoués dans un namespace `capstone-tp06`, supprimé ensuite | ne pas perturber `capstone` |

**Choix à savoir défendre.** Un champ doit avoir un seul propriétaire. Le HPA possède le nombre de pods. Cela évite aussi le conflit avec Argo CD au TP10.

**Noms des ConfigMaps.** `api-settings` pour l'application, `tp07-settings` pour Terraform : aucun conflit.

## 4. Commandes pour reproduire

```sh
# Une fois par cluster (option réservée au TP : kind n'a pas de certificat kubelet valide)
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deploy metrics-server --type json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

docker build -t capstone-api:0.2 . && kind load docker-image capstone-api:0.2 --name devops
helm lint capstone-chart
helm install api capstone-chart -n capstone-tp06 --create-namespace --set image.tag=0.2 --dry-run=server
helm install api capstone-chart -n capstone-tp06 --create-namespace --set image.tag=0.2

kubectl -n capstone-tp06 create deployment load --image=busybox:1.37 --replicas=4 -- \
  sh -c 'while true; do wget -q -O- http://capstone-api/health >/dev/null; done'
kubectl -n capstone-tp06 get hpa -w
kubectl -n capstone-tp06 delete deploy load

helm uninstall api -n capstone-tp06 && kubectl delete ns capstone-tp06
```

L'image doit être construite depuis cette branche ou une suivante : `/ready` n'affiche `stage` qu'à partir du TP6.

## 5. Sorties réelles (24 décembre 2026)

Sortie complète : [evidence/helm-hpa-rollback.txt](evidence/helm-hpa-rollback.txt).

```text
1 chart(s) linted, 0 chart(s) failed
$ curl -s /ready
{"ready":true,"stage":"local"}
$ kubectl exec deploy/capstone-api -- printenv DEMO_VALUE
factice-tp
```

HPA pendant 90 secondes de charge :

| Heure (UTC) | CPU / cible | Pods |
|---|---|---:|
| 09:08:38 | 5 % / 65 % | 2 |
| 09:08:59 | 89 % / 65 % | 2 |
| 09:09:09 | 237 % / 65 % | 3 |
| 09:09:29 | 232 % / 65 % | 4 |

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| `kubectl set env --list` n'affiche rien | il liste seulement `env`, pas `envFrom`. Vérifier avec `kubectl exec … -- printenv` |
| HPA en `<unknown>` au début | attendre la première mesure de metrics-server ; `requests.cpu` est obligatoire |
| CPU toujours à 230 % avec 4 pods | le maximum est atteint. Il faudrait augmenter `maxReplicas` ou la limite CPU ; gardé à 4 pour la machine du TP |
| Une sonde a dépassé son délai pendant la charge | limite de 250 m CPU atteinte. `timeoutSeconds: 2` et 3 échecs tolérés évitent les redémarrages en boucle |

## 7. Réponses aux exercices

**1. Lire la configuration dans l'API.** `/ready` renvoie `APP_STAGE`, qui vient de la ConfigMap.

**2. Casser la readiness.** Chemin remplacé par `/absent`. Les nouveaux pods restent `0/1` avec `HTTP probe failed with statuscode: 404`. Les endpoints montrent `ready=false` pour eux et `ready=true` pour les trois anciens : les utilisateurs ne voient pas la panne. Le rollout s'arrête de lui-même.

**3. `rollout undo`.** Retour à la révision précédente, `successfully rolled out`.

**4. Charge et HPA.** Voir le tableau. Événements : `New size: 3` puis `New size: 4`, `cpu resource utilization above target`.

**5. Exercice IA.** `values.yaml` proposé par l'IA, puis contrôlé :
- `helm lint` : 0 erreur ;
- `--dry-run=server` : l'API Kubernetes accepte les 5 objets ;
- `helm template --set autoscaling.enabled=false` : `replicas: 2` présent et aucun HPA, donc jamais les deux ensemble.

**Liveness ou readiness ?** Readiness : « puis-je recevoir du trafic ? », sinon le pod est retiré du Service. Liveness : « suis-je bloqué ? », sinon le conteneur est redémarré.

## 8. Livrables et barème (/20)

- [x] Manifestes : `config.yaml`, `deployment.yaml`, `hpa.yaml`
- [ ] Capture de `kubectl get hpa` — sortie jointe, **capture d'écran humaine**
- [x] Chart Helm, lint OK
- [x] Qualité : aucun vrai secret dans `config.yaml`

## 9. Ce qu'il te reste à faire

Relancer la charge et capturer `kubectl get hpa` avec 4 pods.
