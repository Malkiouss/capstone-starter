# TP01 · Organiser le premier sprint

Le starter existait, avec FastAPI et deux tests. ROLES.md contenait uniquement le mot ROLES. Les quatre responsabilités et les critères de fin sont maintenant documentés. Dépôt : https://github.com/Malkiouss/capstone-starter.

## Backlog proposé par IA à valider en équipe

| En tant que… | Je veux… | Vérification |
|---|---|---|
| Développeur | lancer l’API localement | /health retourne HTTP 200 |
| Relecteur | repérer une régression | test rouge visible sur la PR |
| Exploitant | redéployer la même image | tag explicite chargé dans kind |
| Exploitant | connaître la disponibilité | cible Prometheus UP |
| Responsable sécurité | tracer une intervention | autorisation enregistrée avant écriture |

La vérification technique associe chaque carte à une observation. La validation des priorités appartient à l’équipe. Faire passer les cartes dans Backlog, Prêt, En cours, En revue et Terminé. Mesurer le lead time entre création et fin de la première carte. Conserver les deux horodatages.
Vérification locale : `ruff check .` → All checks passed! ; `pytest -q` → 2 passed, 1 warning in 0.70s. La fiche demande aussi une capture Notion et des titulaires réels.

## Sprint et mesures DORA

Le développeur propose une modification FastAPI. Un équipier la relit après lint et tests. Docker construit l’image, kind l’exécute, puis les métriques et les incidents alimentent le backlog. Plan du premier sprint : démarrer l’API, protéger main, automatiser les tests et livrer l’image. Le Kanban rend visibles les files d’attente et les blocages entre ces étapes.

Mesurer la fréquence de déploiement par nombre de livraisons sur une période, le délai de livraison entre commit et mise en service, le taux d’échec par fraction de déploiements causant un incident et le délai de rétablissement entre incident et reprise. Le lead time de la carte Notion commence à sa création ; il couvre aussi l’attente avant développement.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Lien du depot. Lien du dépôt vérifié.
- [ ] Capture du tableau Notion. Créer les cartes et joindre la capture.
- [ ] Fichier ROLES.md avec la definition of done. Renseigner les titulaires dans ROLES.md.
- [ ] Qualite : etapes reproductibles (README), commits propres, aucun secret. Lint et tests exécutés, revue à obtenir.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).
