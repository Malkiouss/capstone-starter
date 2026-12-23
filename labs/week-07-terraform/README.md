# TP07 · Plan et dérive

Le starter gérait directement le namespace capstone. Détruire cette ressource aurait supprimé les objets des autres TP. Le module utilise capstone-tp07 et son ConfigMap tp07-settings. La validation de la variable écarte le namespace applicatif. Le provider cible kind-devops.

```sh
cd infra
tofu init
tofu fmt -check -recursive
tofu validate
tofu plan -out=tfplan
tofu apply tfplan
kubectl --context kind-devops -n capstone-tp07 patch cm tp07-settings --type merge -p '{"data":{"LOG_LEVEL":"debug"}}'
tofu plan
tofu plan -destroy -out=tfplan-destroy
tofu apply tfplan-destroy
```

Lire les deux adresses dans le plan de destruction avant application. Le second plan doit comparer la valeur distante debug à info dans Git. Un backend S3 partagerait l’état entre équipiers et demanderait contrôle d’accès et verrouillage. Ici le backend est local. Revue IA : le contexte et le nom sont contraints et le plan binaire est exclu de Git.

## Preuves de cette exécution

```text
Plan: 2 to add, 0 to change, 0 to destroy.
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
~ "LOG_LEVEL" = "debug" -> "info"
Plan: 0 to add, 1 to change, 0 to destroy.
Destroy complete! Resources: 2 destroyed.
```

Le namespace capstone était encore accessible après destruction. OpenTofu a été utilisé comme prévu dans les prérequis. Les deux adresses détruites appartenaient au module lab.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Dossier infra/ dans le depot. Module et provider locaux.
- [x] Sortie de terraform plan. Plan affiché dans le rapport.
- [x] Compte rendu du test de drift. Dérive corrigible détectée.
- [x] Qualite : etapes reproductibles (README), commits propres, aucun secret. Namespace dédié détruit.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).
