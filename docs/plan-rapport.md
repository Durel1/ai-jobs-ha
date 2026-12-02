# Plan du rapport PDF et preuves à collecter

Le rapport est le seul livrable évalué. Capturer les commandes et résultats réels, ajouter une légende et une explication sous chaque preuve. Ne jamais inclure les jetons de jointure, mots de passe ou kubeconfigs.

## Ordre suggéré

1. Page de garde : nom, groupe, intitulé, date, architecture un master et deux workers.
2. Architecture : schéma, VMware, hostnames et IP réellement configurées, pings réussis. Préciser toute différence avec les IP d’exemple.
3. Données : `df.shape`, liste des colonnes, valeurs manquantes, explication personnelle d’au moins six colonnes, KPI pandas et interprétation.
4. Application : page, filtres, graphiques et tableau, puis captures `/health` et `/api/stats`. Expliquer comment le Pod et le nœud sont identifiés.
5. Docker : Dockerfile, build, lancement et vérifications HTTP, puis publication de l’image sans secret.
6. MicroK8s : version, `microk8s status --wait-ready`, cluster de trois nœuds `Ready`, jointures expurgées des tokens, labels workers.
7. Kubernetes : namespace, ConfigMap, Deployment, deux Pods sur des workers différents, ressources, probes, Service NodePort, Ingress et endpoints.
8. Tests T1 à T6 : état avant/après, horodatage, comportement observé, pertes éventuelles, diagnostic et conclusion personnelle.
9. StatefulSet/PVC, DaemonSet, Job/CronJob : état des objets et limites de hostpath.
10. Rolling update, historique/rollback, cordon/drain/uncordon : commandes et résultat observé.
11. Réponses aux 10 questions explicites de la consigne.
12. Conclusion : réalisations, incidents, corrections, limites.

## Questions à traiter

- Pourquoi un master et deux workers dans un seul cluster plutôt que deux clusters ?
- Que se passe-t-il lors de la panne d’un worker ? Que garantit le Service et que ne garantit-il pas ?
- Pourquoi deux Pods sur le même worker ne protègent-ils pas de la panne de ce worker ?
- Différence entre readinessProbe et livenessProbe ?
- Pourquoi l’anti-affinité `required` peut-elle laisser un Pod Pending ?
- Pourquoi `maxUnavailable: 1` et `maxSurge: 0` ?
- NodePort est-il un load balancer externe ? Quel est l’effet de la panne du nœud d’entrée ?
- Que devient le plan de contrôle lors d’une panne du master unique ?
- Pourquoi un StatefulSet et un PVC hostpath ne garantissent-ils pas une haute disponibilité des données ?
- Comment diagnostiquer CrashLoopBackOff, ImagePullBackOff, OOMKilled et Node NotReady ?

## Valeurs calculées par l’application

Les KPI sont recalculés pour la sélection courante : nombre d’offres, salaire moyen et médian, score moyen de demande, part télétravail, salaires LLM/autres, principaux pays et compétences. Relever les valeurs réellement affichées pendant l’exécution pour les commenter dans le rapport.
