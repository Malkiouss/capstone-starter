# TP06 · Configuration et autoscaling

Le Deployment repris au TP05 avait déjà les sondes et les budgets CPU/mémoire. Le TP ajoute une configuration lue par /ready, un Secret vide injecté par envFrom et un HPA ciblant 65 % des 100 mCPU demandés. Le chart permet de choisir l’image et le nombre initial de réplicas.

Vérification de la proposition IA de values.yaml : `helm lint capstone-chart` et `helm template api capstone-chart -n capstone`. Pour tester une installation indépendante, utiliser `helm install api capstone-chart -n capstone-helm-demo --create-namespace`. Observer la disponibilité avec `kubectl -n capstone get hpa,pods`. Une readiness en échec retire le pod des endpoints disponibles. Revenir à la révision précédente avec `kubectl -n capstone rollout undo deployment/capstone-api`.

## Résultats

Helm : 1 chart(s) linted, 0 chart(s) failed. Le rendu puis l’installation dans capstone-helm-demo ont réussi. La mauvaise route de readiness a produit « HTTP probe failed with statuscode: 404 ». Après rollout undo, kubectl a affiché « successfully rolled out ». Le HPA affichait initialement unknown. Une fois metrics-server installé sur kind, la CPU était mesurée à 11 % pour une cible de 65 %. Sous charge, kubectl a ensuite affiché 108 % avec deux réplicas puis 127 % avec quatre. L’API a retourné {"ready":true,"stage":"local"}.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Manifestes (config, deployment, hpa). Configuration, sondes, ressources et HPA appliqués.
- [ ] Capture kubectl get hpa. Joindre la capture sous charge.
- [x] Chart Helm lint OK. Lint, rendu et installation réussis.
- [x] Qualite : etapes reproductibles (README), commits propres, aucun secret. Rollback vérifié.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).

La campagne bornée de 105 secondes a reçu 16 217 réponses via le port-forward. Les événements du cluster signalent aussi des timeouts de sondes pendant la charge. Les quatre réplicas prouvent la réaction du HPA, mais le port-forward d’un Service sélectionne un pod et ne constitue pas un benchmark de répartition entre pods.
