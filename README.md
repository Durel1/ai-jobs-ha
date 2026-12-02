# AI Jobs Market Dashboard — MicroK8s HA intra-cluster

Application Flask/pandas et manifestes du projet. L’architecture cible est un seul cluster MicroK8s : `k8s-master`, `k8s-worker1`, `k8s-worker2`. Les Pods web sont répartis sur les deux workers par anti-affinité obligatoire.

## Données

Le CSV fourni comporte 1 500 offres et 25 colonnes. Copiez `Consignes/ai_jobs_market_2025_2026.csv` vers `data/ai_jobs_market_2025_2026.csv` (l’arborescence du projet inclut ce fichier après préparation). Le tableau de bord calcule les résultats à partir du CSV au démarrage.

## Lancer localement avec Docker

Depuis `ai-jobs-ha/` :

```bash
docker build -t ai-jobs-dashboard:1.0 .
docker run --rm -p 8000:8000 ai-jobs-dashboard:1.0
```

Ouvrir `http://localhost:8000`, puis vérifier `/health` et `/api/stats`.

## Publier l’image

L’image est configurée pour `durel12/ai-jobs-dashboard:1.0` dans `k8s/deployment.yaml`. Créez le dépôt `ai-jobs-dashboard` en visibilité publique dans Docker Hub, puis envoyez l’image :

```bash
docker login
docker tag ai-jobs-dashboard:1.0 durel12/ai-jobs-dashboard:1.0
docker push durel12/ai-jobs-dashboard:1.0
```

L’image doit être accessible par les deux workers. Ne mettez pas de mot de passe dans le dépôt.

## Déploiement

Sur Master A, après que l’image est publiée :

```bash
microk8s kubectl apply -f k8s/namespace.yaml
microk8s kubectl -n ai-jobs create configmap ai-jobs-config --from-literal=APP_TITLE="AI Jobs Market Dashboard"
microk8s kubectl apply -f k8s/deployment.yaml
microk8s kubectl apply -f k8s/service.yaml
microk8s kubectl apply -f k8s/ingress.yaml
microk8s kubectl get pods,svc,ingress -n ai-jobs -o wide
```

Le sujet exige deux réplicas répartis sur deux workers. Avec cette anti-affinité obligatoire, le second Pod reste Pending si l’un des workers est absent : c’est un compromis à démontrer dans le test de panne.

Les objets pédagogiques optionnels/complémentaires du barème sont appliqués séparément :

```bash
microk8s kubectl apply -f k8s/statefulset.yaml
microk8s kubectl apply -f k8s/daemonset.yaml
microk8s kubectl apply -f k8s/job.yaml
microk8s kubectl apply -f k8s/cronjob.yaml
```

Voir `docs/plan-rapport.md` pour la checklist de preuves et les scénarios. Consigner les résultats réellement observés ; ne jamais inventer une capture ou un résultat.

## GitHub Actions

Le workflow `.github/workflows/ci.yml` se déclenche sur les pushes et les pull requests.
Il construit l’image, démarre le dashboard puis vérifie la page d’accueil, `/health` et
`/api/stats`, avec et sans filtres. Consultez l’onglet **Actions** du dépôt après le premier push.
La publication Docker Hub et le déploiement MicroK8s sont effectués séparément.

## Image Docker Hub

L’image `durel12/ai-jobs-dashboard:1.0` est disponible sur
[Docker Hub](https://hub.docker.com/r/durel12/ai-jobs-dashboard).
