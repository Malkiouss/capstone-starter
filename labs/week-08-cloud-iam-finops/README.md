# TP8 — Cloud local : S3, IAM et coût

## 1. Objectif

Créer un bucket et une politique de lecture seule sur un cloud **émulé**, appliquer le moindre privilège et estimer le coût d'une vraie architecture. Rien n'est créé sur AWS.

## 2. Ce qui existait déjà

- Sur `main` : aucun dossier `infra-aws/`. Le code est donc un remplacement écrit pour ce TP.
- Sur la branche `tp/08` : bucket, politique limitée au préfixe `models/`, tags et checklist. Correct, conservé.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| Accès public bloqué sur le bucket | un modèle ne doit jamais devenir public par erreur |
| Tags **obligatoires** (`variables.tf`) | avant, ils étaient posés mais rien ne les imposait |
| Comparaison de deux architectures complètes (`cout.py`) | avant, seules deux durées de stockage étaient comparées |

**Version de LocalStack.** L'image `latest` s'arrête sans jeton (code 55 : `No credentials were found… LOCALSTACK_AUTH_TOKEN`). J'utilise l'image communautaire **4.12.0**, sans compte. Limite : figée, elle ne reçoit plus de correctifs ; réservée au TP et ouverte seulement sur `127.0.0.1`.

## 4. Commandes pour reproduire

```sh
docker run -d --name tp08-emulateur -p 127.0.0.1:4566:4566 localstack/localstack:4.12.0
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1
cd infra-aws
tofu init && tofu validate && tofu plan -out=tfplan && tofu apply tfplan
aws --endpoint-url=http://127.0.0.1:4566 s3 ls
python3 cout.py
tofu destroy && docker rm -f tp08-emulateur
```

## 5. Sorties réelles (24 décembre 2026)

Sortie complète : [evidence/localstack.txt](evidence/localstack.txt).

```text
Apply complete! Resources: 3 added, 0 changed, 0 destroyed.
$ aws s3 ls
2026-12-24 10:08:37 capstone-models-tp08
$ tofu plan -var 'tags={Project="capstone"}'
Error: Invalid value for variable
Tags obligatoires : Project, Environment et Owner.
$ tofu destroy
Destroy complete! Resources: 3 destroyed.
```

## 6. Checklist IAM (10 lignes)

1. Une seule action autorisée : `s3:GetObject`.
2. Un seul bucket visé, jamais `*`.
3. Un seul préfixe : `models/*`.
4. Aucun droit d'écriture ni de suppression.
5. Aucun droit IAM : la politique ne peut pas s'agrandir elle-même.
6. Accès public bloqué par les quatre réglages S3.
7. Aucune vraie clé dans le code : `test`/`test` seulement.
8. En réel : un rôle temporaire, pas d'utilisateur avec clé permanente.
9. Tags obligatoires, pour savoir à qui appartient la ressource.
10. Revue régulière, et suppression des droits non utilisés.

LocalStack enregistre la politique mais je n'ai pas testé qu'il **bloque** un accès interdit.

## 7. Estimation de coût

Tarifs lus le 24 décembre 2026 dans les catalogues publics AWS (us-east-1) par [`cout.py`](../../infra-aws/cout.py).

**Hypothèses** : 730 h par mois, 2 instances de 0,25 vCPU ARM, 10 Go de modèles, 10 000 lectures, hors taxes et sans free tier. **Non compris** : transfert sortant, adresses IPv4 publiques, NAT, journaux, base de données.

| Poste (USD/mois) | A. ECS Fargate | B. EKS Fargate |
|---|---:|---:|
| Plan de contrôle | 0 | 73,00 |
| Calcul | 14,42 | 17,02 |
| Load balancer (heures) | 16,43 | 16,43 |
| Load balancer (trafic, majorant) | 5,84 | 5,84 |
| Stockage S3 | 0,23 | 0,23 |
| **Total** | **36,92** | **112,52** |

**Conclusion.** Pour une seule petite API, A coûte environ trois fois moins : le plan de contrôle Kubernetes représente 65 % de B. EKS devient intéressant quand plusieurs services partagent le même cluster.

## 8. Problèmes et solutions

| Problème | Solution |
|---|---|
| `localstack/localstack` exige un jeton | version 4.12.0 fixée |
| Trivy signale AWS-0132 (HIGH) : pas de clé KMS dédiée | accepté avec justification écrite au TP10 |
| Trivy signale versioning (MEDIUM) et logs (LOW) absents | acceptés pour un bucket émulé et vide ; à activer en réel |

## 9. Réponses aux exercices

**1. Lister les buckets.** `aws --endpoint-url=http://127.0.0.1:4566 s3 ls`, voir §5.

**2. Restreindre à un préfixe.** `arn:aws:s3:::capstone-models-tp08/models/*`.

**3. Tags obligatoires.** Le plan échoue si `Project`, `Environment` ou `Owner` manque.

**4. Comparer deux architectures.** Voir §7.

**5. Exercice IA : comparer les clouds.** Tableau proposé par l'IA :

| Besoin | AWS | Google Cloud | Azure | Contrôle |
|---|---|---|---|---|
| Stockage objet | S3 (bucket) | Cloud Storage (bucket) | Blob Storage (conteneur) | Azure vérifié : « A container organizes a set of blobs » |
| Kubernetes géré | EKS | GKE | AKS | voir ci-dessous |
| Conteneur sans serveur | ECS Fargate | Cloud Run | Container Apps | non vérifié sur site officiel |
| Identités | IAM | Cloud IAM | Entra ID + RBAC | non vérifié sur site officiel |

Prix du plan de contrôle Kubernetes vérifiés :
- AWS : 0,10 USD/h ([catalogue EKS](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEKS/current/us-east-1/index.json)) ;
- Google : 0,10 USD/h, avec 74,40 USD de crédit mensuel ([page GKE](https://cloud.google.com/kubernetes-engine/pricing)) ;
- Azure : il existe un niveau Free ([page AKS](https://learn.microsoft.com/en-us/azure/aks/free-standard-pricing-tiers)).

Ce que le contrôle a apporté : EKS Fargate ajoute 256 Mo par pod ([documentation AWS](https://docs.aws.amazon.com/eks/latest/userguide/fargate-pod-configuration.html)). Le calcul de B a donc été fait avec 1 Go et non 0,5 Go.

## 10. Livrables et barème (/20)

- [x] Dossier `infra-aws/`
- [x] Checklist IAM (10 lignes)
- [x] Estimation de coût avec hypothèses — la fiche cite le **calculateur officiel** : export humain à joindre
- [x] Qualité : aucune vraie clé, tout est détruit

## 11. Ce qu'il te reste à faire

Refaire l'architecture A dans [calculator.aws](https://calculator.aws) avec les mêmes hypothèses, comparer à 36,92 USD et joindre l'export.
