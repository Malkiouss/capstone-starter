# TP10 — Sécuriser le pipeline et déployer en GitOps

## 1. Objectif

Refuser automatiquement un code ou une image dangereuse, lister les composants de l'image (SBOM), et laisser Argo CD appliquer ce qui est dans Git.

## 2. Ce qui existait déjà

- Sur `main` : aucun workflow de sécurité, aucune Application Argo CD. Ces fichiers sont donc écrits pour ce TP.
- Sur la branche `tp/10` : premier `security.yml`, Argo CD installé, Application `capstone` en état `Unknown`, 53 alertes HIGH laissées ouvertes.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| Image `python:3.12-alpine`, paquets à jour, `pip` retiré | 53 alertes HIGH → 0 vulnérabilité connue |
| Pods sans root, disque en lecture seule, aucun privilège | limite les dégâts si l'API est piratée |
| Trivy bloque HIGH et CRITICAL, sur l'image et les configurations | avant : CRITICAL sur l'image seulement |
| Actions épinglées par commit | un tag déplacé ne peut pas changer le code exécuté |
| `.trivyignore` commenté | aucune exception sans motif écrit |
| Démonstration Argo CD sur une révision **déjà publique** | prouver Synced et self-heal sans droit de push |

**Choix à savoir défendre : HPA et Argo CD.** Si Git impose un nombre de pods et que le HPA en veut un autre, Argo CD annule sans fin le travail du HPA. Trois protections : pas de champ `replicas` dans `k8s/deployment.yaml` (TP6), `ignoreDifferences` sur `/spec/replicas`, et `RespectIgnoreDifferences=true`.

## 4. Commandes pour reproduire

```sh
# Scans
gitleaks git . --redact
docker build -t capstone-api:0.3 .
trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 capstone-api:0.3
trivy config --severity HIGH,CRITICAL --ignorefile .trivyignore --exit-code 1 .
syft capstone-api:0.3 -o cyclonedx-json > sbom.json

# Argo CD : --server-side, car une CRD dépasse la taille permise par l'apply classique
kubectl create namespace argocd
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Démonstration sur la branche main publique
kubectl create namespace capstone-gitops-demo
kubectl apply -f argocd/demo-public.yaml
kubectl -n argocd get applications
kubectl scale deploy/capstone-api --replicas=5 -n capstone-gitops-demo

# Application du projet, après publication de la branche
kubectl apply -f k8s/00-namespace.yaml -f argocd/project.yaml -f argocd/application.yaml
```

## 5. Sorties réelles (24 décembre 2026)

**Blocage démontré en local** avec la même règle que la CI :

| Image | Vulnérabilités corrigibles | Code de sortie Trivy |
|---|---|---:|
| `python:3.9.0-alpine3.12`, ancienne exprès | 11 CRITICAL, 48 HIGH | **1** (bloqué) |
| `capstone-api:0.3` | 0 | **0** (accepté) |

**Secrets** : `34 commits scanned`, `no leaks found`.

**SBOM** : [sbom.cdx.json.gz](sbom.cdx.json.gz), format CycloneDX, 1 007 entrées dont 63 bibliothèques.

**Argo CD** ([sortie complète](evidence/argocd.txt)) :

```text
NAME            SYNC STATUS   HEALTH STATUS
capstone        Unknown       Healthy
capstone-demo   Synced        Healthy

09:13:11 replicas=5 sync=Synced santé=Healthy
09:13:12 replicas=2 sync=Synced santé=Healthy
```

Argo CD a ramené 5 pods à 2 en une seconde environ.

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| `capstone` reste `Unknown` : `unable to resolve 'tp/10-devsecops-gitops' to a commit SHA` | la branche n'est pas publiée (push refusé, 403). Se débloque dès la publication |
| Debian ne propose **aucun** correctif pour les 53 alertes | attendre ne servait à rien : changement d'image de base |
| Scaler l'application réelle ne démontrerait rien | le HPA corrigerait lui aussi ; la démonstration utilise une version sans HPA |
| Alpine utilise musl et non glibc | tests, démarrage et `/health` vérifiés avec la nouvelle image |

## 7. Réponses aux exercices

**1. Corriger une vulnérabilité HIGH.** Avant : 53 lignes HIGH, soit 16 CVE distinctes, aucune corrigible ([détail](evidence/trivy-avant-apres.md)). Après : 0. L'image compressée passe de 57,3 à 34,9 Mo.

**2. Ignorer une alerte avec justification.** `AWS-0132` : le bucket n'a pas de clé KMS dédiée. Le constat est exact, mais **non applicable** : le bucket n'existe que dans LocalStack et sans donnée. C'est donc une exception acceptée plutôt qu'un pur faux positif. Motif, responsable et date de revue sont dans `.trivyignore`.

**3. Modifier une réplique via PR.** Ici, on modifie `minReplicas` dans `k8s/hpa.yaml`, on ouvre une PR, et Argo CD applique après la fusion. Partie PR **non faite** : push refusé. Ce qui est vérifié : changer la révision Git suivie (`main` → `feat/tp5-kubernetes`) met le cluster à jour en moins de 15 s.

**4. Rollback par `git revert`.** Même principe : le revert crée un commit et Argo CD l'applique. Le retour à la révision `main` a été vérifié ; le `git revert` lui-même est démontré au TP2. Un `kubectl rollout undo` serait annulé par Argo CD, car Git reste la référence.

**5. Exercice IA : triage.**

| Alerte | Proposition de l'IA | Contrôle | Décision |
|---|---|---|---|
| CVE dans `mount`, `login`, `util-linux`, `perl-base` | outils non utilisés par l'API | absents de l'image Alpine d'après le scan | supprimées par le changement de base |
| CVE dans `libsqlite3-0`, `libc6` | l'API n'utilise pas SQLite, mais utilise la libc | pas de correctif Debian | supprimées par le changement de base |
| 6 CVE dans `pip` | pip ne sert qu'à la construction | l'API démarre sans pip | pip retiré |
| KSV-0014 et KSV-0118 (pod trop permissif) | vraies alertes | manifeste relu | corrigées |
| AWS-0132 | risque accepté | bucket émulé uniquement | exception écrite |

**Vocabulaire.** Shift-left : contrôler tôt. SAST : analyse du code. DAST : test de l'application lancée. SCA : analyse des dépendances. SBOM : liste des composants. Pour aller plus loin : signer l'image avec cosign et publier sa provenance.

## 8. Livrables et barème (/20)

- [x] Workflow `security.yml` — validé par actionlint, **jamais exécuté sur GitHub**
- [ ] SBOM (artefact) — fichier local fourni ; l'artefact Actions attend la publication
- [ ] Capture de l'Application Synced — sortie texte jointe, **capture d'écran humaine**
- [x] Qualité : exceptions justifiées, aucun secret

## 9. Ce qu'il te reste à faire

1. Publier la branche, vérifier que le job `security` est vert et télécharger l'artefact SBOM.
2. Ouvrir l'interface Argo CD, changer le mot de passe `admin`, capturer `capstone-demo` puis `capstone` en `Synced`.
3. Faire l'exercice 3 par une vraie PR.
