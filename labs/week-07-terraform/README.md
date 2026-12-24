# TP7 — Terraform sur le cluster local

## 1. Objectif

Décrire des ressources Kubernetes dans du code, lire le plan avant d'agir, détecter une modification faite à la main, puis tout détruire proprement.

## 2. Ce qui existait déjà

- Sur `main` : un `infra/main.tf` qui gérait directement le namespace `capstone`.
- Sur la branche `tp/07` : un module `namespace`, une variable contrôlée et un namespace dédié. Correct, conservé.

## 3. Ce qui a été fait

- Cycle complet rejoué : init, fmt, validate, plan, apply, drift, correction, destroy.
- Exercice du backend distant réellement exécuté, sur LocalStack : [infra/exemples/backend-distant](../../infra/exemples/backend-distant).
- Analyse de sécurité avec Trivy : 0 problème HIGH ou CRITICAL.

**Outil.** `terraform` n'est pas installé. OpenTofu 1.13.13 est utilisé, comme la fiche l'autorise. Les commandes sont les mêmes : remplacer `tofu` par `terraform`.

**Choix à savoir défendre : le namespace `capstone-tp07`.** La fiche crée le namespace `capstone`, où l'API est déployée. `terraform destroy` supprimerait donc aussi l'API. Terraform gère ici un namespace à lui, et une règle de validation refuse tout autre nom :

```text
$ tofu plan -var namespace=capstone
Error: Invalid value for variable
Utiliser le namespace réservé au TP07.
```

## 4. Commandes pour reproduire

```sh
cd infra
tofu init
tofu fmt -check -recursive && tofu validate
tofu plan -out=tfplan
tofu apply tfplan
kubectl --context kind-devops -n capstone-tp07 get configmap

# Drift
kubectl --context kind-devops -n capstone-tp07 patch cm tp07-settings --type merge -p '{"data":{"LOG_LEVEL":"debug"}}'
tofu plan -detailed-exitcode     # code 2 = différence
tofu apply

# Fin du TP
tofu plan -destroy -out=tfplan-destroy
tofu apply tfplan-destroy
```

## 5. Sorties réelles (24 décembre 2026)

Sortie complète du plan et du cycle : [evidence/cycle-et-drift.txt](evidence/cycle-et-drift.txt).

```text
  # module.lab.kubernetes_config_map.settings will be created
  # module.lab.kubernetes_namespace.lab will be created
Plan: 2 to add, 0 to change, 0 to destroy.
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
```

Après destruction, `capstone-tp07` est introuvable et `capstone` est toujours `Active`.

### Compte rendu du test de drift

1. État de départ : `LOG_LEVEL=info`, et `tofu plan` répond `No changes`.
2. Modification à la main avec `kubectl patch` : `LOG_LEVEL=debug`.
3. `tofu plan` affiche `~ "LOG_LEVEL" = "debug" -> "info"`, `1 to change`, code de sortie 2.
4. `tofu apply` remet `info` : `0 added, 1 changed, 0 destroyed`.
5. Leçon : une modification à la main est perdue au prochain apply. Il faut changer le code.

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Un `destroy` de `capstone` supprimerait l'API | namespace dédié et validation du nom |
| Au premier essai, `kubectl patch` a échoué dans mon script et le plan ne montrait aucun drift | sortie contrôlée, script corrigé, cycle rejoué entièrement |
| Le `tfstate` peut contenir des secrets | exclu par `.gitignore`, ainsi que les plans |

## 7. Réponses aux exercices

**1. Variable pour le nom.** `var.namespace` dans `infra/variables.tf`, avec validation.

**2. Module namespace.** `infra/modules/namespace` crée le namespace et sa ConfigMap, et renvoie le nom en sortie.

**3. Drift.** Voir le compte rendu.

**4. Lire un backend distant (S3).** Un premier projet enregistre son état dans un bucket S3 émulé ; un second lit sa sortie avec `terraform_remote_state` :

```text
$ aws s3 ls s3://capstone-tfstate --recursive
2026-12-24 10:07:43        565 tp07/demo.tfstate
$ cd lecteur && tofu init && tofu apply
namespace_lu = "capstone-tp07"
```

Intérêt : l'équipe partage un seul état, et `use_lockfile` empêche deux `apply` simultanés. Pour le rejouer, démarrer LocalStack (voir TP8), créer le bucket `capstone-tfstate`, puis `tofu init && tofu apply` dans chaque dossier. Sortie : [evidence/backend-distant.txt](evidence/backend-distant.txt).

**5. Exercice IA.** Le code du backend a été généré par l'IA, puis contrôlé : `fmt`, `validate`, exécution réelle, analyse Trivy. Points de sécurité relus : aucune vraie clé (`test`/`test`), adresse `127.0.0.1` seulement, pas de cible AWS réelle.

**Idempotence.** Relancer le même code sans changement ne fait rien : `No changes`.

## 8. Livrables et barème (/20)

- [x] Dossier `infra/`
- [x] Sortie de `terraform plan`
- [x] Compte rendu du test de drift
- [x] Qualité : aucun `tfstate` ni `tfvars` commité

## 9. Ce qu'il te reste à faire

Rien d'obligatoire. À l'oral, savoir expliquer le choix de `capstone-tp07` et lire un plan : `+` crée, `~` modifie, `-` détruit.
