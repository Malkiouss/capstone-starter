# TP10 · Contrôles de sécurité et GitOps

Le starter ne contenait ni workflow security ni Application. Le workflow analyse l’historique avec masquage des résultats sensibles, construit l’image, produit un inventaire CycloneDX et bloque sur CRITICAL. Avant toute exception, consigner le paquet, la version, l’avis et la preuve d’inapplicabilité. Une alerte HIGH réelle demande une mise à jour suivie d’un second scan. Aucune exception anticipée.

Installer Argo CD dans argocd avec kubectl apply --server-side, puis appliquer argocd/application.yaml après publication de la branche. Le HPA gère spec.replicas. Tester self-heal en modifiant APP_STAGE dans api-settings. Modifier minReplicas par PR pour changer le plancher et utiliser git revert pour annuler. Vérifier le retour à la valeur Git.

Le triage IA exige le rapport du scanner, la présence de la dépendance et la version corrigée dans l’avis éditeur. Le résultat Synced et l’artefact Actions dépendent de la publication de la branche.

## Scan local

Gitleaks a examiné 25 commits et signalé « no leaks found ». Syft a inventorié 2 840 composants dans capstone-api:0.2 (CycloneDX). Trivy a renvoyé 53 occurrences HIGH et 0 CRITICAL pour Debian 13.8. Aucune des 53 lignes n’indiquait FixedVersion. Une même CVE peut concerner plusieurs paquets binaires d’un même paquet source. La règle CI CRITICAL laisserait passer cette image. Garder ces alertes ouvertes et vérifier un nouveau build lorsque l’éditeur fournit un correctif. Aucune exclusion créée sans preuve d’un faux positif.

Argo CD a été installé avec apply --server-side dans le namespace argocd. Le manifeste de l’Application a été accepté. Sa révision source est une branche locale que le compte courant ne peut pas publier.

Le contrôleur a d’abord signalé que le projet default était absent. argocd/project.yaml déclare désormais un projet limité à la source attendue et au namespace capstone. Appliquer le projet avant l’Application. k8s/kustomization.yaml contient seulement les quatre manifestes applicatifs. Les identités de l’agent sont déployées séparément. Pour une installation manuelle depuis cette révision : appliquer namespace.yaml puis utiliser `kubectl --context kind-devops apply -k k8s`.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Workflow security.yml. Workflow fourni.
- [ ] SBOM (artefact). SBOM local disponible ; artefact Actions après publication.
- [ ] Capture de l’Application Synced. Capture Synced après publication.
- [ ] Qualite : etapes reproductibles (README), commits propres, aucun secret. Triage local et périmètre GitOps documentés.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).

Le statut observé est Unknown. Le contrôleur a signalé un délai de connexion au repo-server pendant son démarrage. Le test en lecture de la branche distante restera bloqué tant que la PR ne pourra pas être publiée. Le miroir Git sans authentification proposé dans kind a été écarté par le contrôle automatique car il aurait rendu le dépôt et les fiches accessibles aux autres pods.
