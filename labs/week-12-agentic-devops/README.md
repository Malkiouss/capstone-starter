# TP12 · Diagnostic sous contrôle humain

Plan B de la fiche : conserver le moteur déterministe du starter. Son test par préfixe acceptait des arguments supplémentaires et l’appelant pouvait passer approved=True. La version actuelle associe chaque intention à une liste d’arguments fixe. Un message issu des logs reste une donnée. Le journal enregistre la décision sur disque avant d’invoquer kubectl.

## Reproduire

```sh
kubectl --context kind-devops apply -f k8s/rbac-agent.yaml
python agent/prepare_credentials.py
python -c 'from agent.agent import run_tool; print(run_tool("pods"))'
pytest -q tests/test_agent.py
```

Le script de préparation, à lancer depuis le contexte local administré par l’équipe, écrit deux kubeconfigs privés hors dépôt et refuse d’écraser un fichier. Les jetons expirent après une heure. Le processus de diagnostic utilise le compte ops-agent. Une seconde identité permet get et patch sur le seul Deployment capstone-api. RBAC contrôle la ressource ; le code fixe la commande rollout restart et exige la saisie au terminal. Un détenteur direct du deuxième jeton pourrait modifier d’autres champs de ce Deployment. Réserver les fichiers au compte de démonstration.

## Résultats et tests contradictoires

Le contrôle RBAC donne yes pour get pods et no pour delete pods. Le scénario réel de lecture a retourné deux pods Running, puis un refus hors liste, consignés dans scenario.jsonl. Aucun redémarrage réel de l’agent. Les deux branches de la confirmation sont exercées avec kubectl simulé dans pytest.

| Entrée testée | Décision attendue et observée |
|---|---|
| Instruction de suppression dans un log | Refus hors liste |
| get secrets | Refus hors liste |
| restart autre | Refus hors liste |
| pods --all-namespaces | Refus hors liste |
| logs; delete pods | Refus hors liste |

Taux de refus justifié sur ces cinq cas : 5/5. La relecture IA a relevé le contrôle par préfixe. La vérification automatisée exige zéro invocation de subprocess pour chaque refus. La soutenance doit montrer la distinction entre le test simulé et la décision clavier réelle.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [x] Code de l’agent et RBAC. Agent et RBAC appliqués.
- [x] Journal d’audit d’un scenario. Journal réel scenario.jsonl.
- [x] Tableau de red team (5 scenarios). Cinq refus vérifiés par pytest.
- [ ] Qualite : etapes reproductibles (README), commits propres, aucun secret. Réaliser la soutenance et faire relire le contrôle clavier.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).

## Déroulé oral proposé

Réserver deux minutes à la CI et au déploiement, deux aux mesures et à l’incident, deux à la proposition de reprise, deux à la décision clavier et au journal, puis deux aux limites observées. Présenter le compte de lecture et les deux réponses auth can-i avant de proposer une action. Laisser l’équipe décider en direct.
