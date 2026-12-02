# AI Jobs Market Dashboard sur MicroK8s

Projet de virtualisation et conteneurisation. L’application Flask et pandas analyse 1 500 offres d’emploi. Deux réplicas web sont placés sur deux workers distincts par anti-affinité.

| Machine | Rôle | Adresse du réseau privé |
| --- | --- | --- |
| `k8s-master` | Plan de contrôle | `192.168.56.10` |
| `k8s-worker1` | Worker A1 | `192.168.56.11` |
| `k8s-worker2` | Worker A2 | `192.168.56.12` |

Le plan de contrôle est hébergé par Master A. La redondance des réplicas web couvre la perte d’un worker, avec un délai possible de rétablissement du trafic.

## Lancer le dashboard avec Docker

Le CSV de 1 500 lignes et 25 colonnes est fourni dans `data/ai_jobs_market_2025_2026.csv`. Depuis la racine du dépôt, avec Docker en mode conteneurs Linux :

```bash
docker build --platform linux/amd64 -t ai-jobs-dashboard:1.0 .
docker run --rm -p 8000:8000 ai-jobs-dashboard:1.0
```

Ouvrir `http://localhost:8000`. Depuis un second terminal :

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/api/stats
```

Sous Windows PowerShell, utiliser `curl.exe`. L’image publiée est accessible sur [Docker Hub](https://hub.docker.com/r/durel12/ai-jobs-dashboard) avec `docker pull durel12/ai-jobs-dashboard:1.0`.

## Déployer sur MicroK8s

Les commandes suivantes s’exécutent depuis la racine du dépôt, sur Master A. Le cluster doit comporter les trois nœuds prêts. Les extensions DNS, Ingress, stockage hostpath et métriques ont été utilisées pendant le TP.

```bash
sudo microk8s kubectl get nodes -o wide
sudo microk8s enable dns hostpath-storage ingress metrics-server
sudo microk8s kubectl label nodes k8s-worker1 k8s-worker2 role=app-worker --overwrite
sudo microk8s kubectl apply -f k8s/namespace.yaml

sudo microk8s kubectl -n ai-jobs create configmap ai-jobs-config \
  --from-literal='APP_TITLE=AI Jobs Market Dashboard' --dry-run=client -o yaml |
  sudo microk8s kubectl apply -f -

sudo microk8s kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/ingress.yaml
sudo microk8s kubectl -n ai-jobs rollout status deployment/ai-jobs --timeout=120s
sudo microk8s kubectl -n ai-jobs get pods,svc,ingress -o wide
```

Le manifeste de base utilise le tag `1.0` du registre. Pour reproduire la mise à jour vers `1.1` du TP, construire cette image, l’exporter et l’importer intégralement sur les deux workers. Configurer ensuite `imagePullPolicy: IfNotPresent` avec le nouveau tag. Vérifier la disponibilité de l’image dans containerd sur chaque worker avant le rollout.

```bash
curl -fsS http://192.168.56.10:30080/health
curl -fsS 'http://192.168.56.10:30080/api/stats?country=USA&category=AI%20Engineering'
curl -fsS --resolve ai-jobs.local:80:192.168.56.10 http://ai-jobs.local/health
```

Le filtre renvoie 247 offres. Adapter les IP aux VMs utilisées.

## Composants complémentaires

```bash
sudo microk8s kubectl apply -f k8s/statefulset.yaml -f k8s/daemonset.yaml
sudo microk8s kubectl apply -f k8s/job.yaml -f k8s/cronjob.yaml
sudo microk8s kubectl -n ai-jobs get statefulset,pvc,daemonset,job,cronjob
```

Redis utilise un volume local au nœud. Le DaemonSet lance un agent par worker. Le Job `csv-check` illustre une exécution ponctuelle et le CronJob `health-report` vérifie le Service toutes les cinq minutes. Voir [le plan des preuves](docs/plan-rapport.md).

## Intégration continue

Le workflow [Dashboard CI](.github/workflows/ci.yml) s’exécute sur les pushes et les pull requests. Il construit l’image, attend la disponibilité de `/health`, puis vérifie la page d’accueil et les statistiques avec et sans filtres. Les étapes de publication Docker Hub et de déploiement MicroK8s sont manuelles.

[Historique GitHub Actions](https://github.com/Durel1/ai-jobs-ha/actions/workflows/ci.yml)
