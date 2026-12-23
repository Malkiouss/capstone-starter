# TP08 · Stockage et moindre privilège

Le starter ne contenait pas infra-aws. Le remplacement définit un bucket et une politique de lecture limitée au préfixe models/. Plan B : examiner le plan sans appliquer. L’image Docker LocalStack actuelle demande un jeton de développeur. Source : [documentation LocalStack](https://docs.localstack.cloud/aws/getting-started/auth-token/).

## Checklist IAM

1. Pointer S3 sur la boucle locale.
2. Pointer IAM et STS vers le même émulateur.
3. Employer les identifiants factices de test.
4. Désactiver la découverte des credentials de la machine virtuelle.
5. Autoriser uniquement GetObject.
6. Restreindre la ressource au bucket créé.
7. Restreindre les clés au préfixe models/.
8. Écarter les droits d’écriture et de suppression.
9. Identifier le projet, l’environnement et le propriétaire par tags.
10. Vérifier la politique effective avant d’attacher un principal.

Depuis infra-aws, exécuter `tofu init && tofu validate && tofu plan`. Sur l’émulateur actif, la vérification de création utilise `AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1 aws --endpoint-url=http://127.0.0.1:4566 s3 ls`.

## Hypothèses FinOps

Comparer 10 Go de modèles et 10 000 lectures par mois en us-east-1, sans transfert sortant. Architecture A : stockage seul. Architecture B : même stockage et une machine allumée 730 h/mois. Le delta est 730 fois le tarif horaire, plus le disque. Export du calculateur et prix régionaux à joindre avant toute conclusion chiffrée.

## Devis de stockage reproductible

Deux politiques de conservation dans S3 Standard, un mois en us-east-1, hors taxes, crédits, écriture initiale et transfert. Une seule version de 10 Go coûte 10 × 0,023 + 10 000 × 0,0000004 = **0,234 USD/mois**. Garder aussi la version précédente (20 Go au total, mêmes lectures) coûte **0,464 USD/mois**. Le surcoût mensuel de 0,230 USD préserve la possibilité de revenir au modèle précédent. Ces montants sont des estimations issues du catalogue publié le 14 décembre 2026. Aucun service AWS commandé. [Catalogue régional AWS](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json)

Comparaison IA à vérifier : S3, Google Cloud Storage et Azure Blob Storage proposent du stockage objet. Les unités de facturation, classes d’accès et frais de lecture diffèrent ; seule la ligne AWS a été chiffrée ici. [AWS S3](https://aws.amazon.com/s3/), [Cloud Storage](https://cloud.google.com/storage), [Azure Blob Storage](https://azure.microsoft.com/products/storage/blobs/).

## Exécution sur émulateur

Le plan seul a d’abord été validé avec OpenTofu. Pour exécuter le cycle complet sans jeton, le test local a utilisé l’ancienne image Community localstack/localstack:4.12.0, publiée avant le changement de distribution. La CLI a affiché « 2026-12-23 21:07:21 capstone-models-tp08 ». OpenTofu a affiché « Apply complete! Resources: 2 added, 0 changed, 0 destroyed. » puis « Destroy complete! Resources: 2 destroyed. ». Pour reproduire : démarrer cette image avec `docker run --rm -d --name tp08-emulateur -p 127.0.0.1:4566:4566 localstack/localstack:4.12.0`, attendre /_localstack/health, puis lancer le plan, son application et les vérifications depuis infra-aws. Arrêter uniquement le conteneur créé pour cet essai.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Dossier infra-aws/. Dossier infra-aws et deux ressources testées.
- [x] Checklist IAM (10 lignes). Checklist de dix contrôles.
- [ ] Estimation de cout avec hypotheses. Deux estimations sourcées ; export du calculateur à joindre.
- [x] Qualite : etapes reproductibles (README), commits propres, aucun secret. Destruction vérifiée.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).
