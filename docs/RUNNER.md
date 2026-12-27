# Guide d'installation du runner self-hosted

Le job `deploy` du pipeline s'exécute sur un **runner GitHub Actions self-hosted** installé sur la machine de déploiement. Ce guide décrit son installation sous Windows avec Docker Desktop.

## 1. Prérequis

- Windows 10/11 (64 bits) ;
- **Docker Desktop** démarré, moteur Linux (conteneurs Linux) ;
- Git, PowerShell 7 (`pwsh`) ;
- un accès au dépôt GitHub avec les droits d'administration (pour enregistrer le runner).

Le runner est étiqueté `taskflow-deploy`. Le workflow cible :

```yaml
runs-on: [self-hosted, Windows, X64, taskflow-deploy]
```

Les labels `self-hosted`, `Windows` et `X64` sont ajoutés automatiquement par GitHub ; seul `taskflow-deploy` est personnalisé.

## 2. Télécharger et extraire le runner

Dans PowerShell :

```powershell
$dir = "$env:USERPROFILE\actions-runner-taskflow"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$zip = "$env:TEMP\actions-runner-win-x64-2.339.1.zip"
Invoke-WebRequest -Uri "https://github.com/actions/runner/releases/download/v2.339.1/actions-runner-win-x64-2.339.1.zip" -OutFile $zip
Expand-Archive -Path $zip -DestinationPath $dir -Force
Set-Location $dir
```

## 3. Enregistrer le runner auprès du dépôt

1. Sur GitHub : **Settings → Actions → Runners → New self-hosted runner → Windows**.
2. Copiez le jeton (`TOKEN`) affiché dans l'étape de configuration.
3. Configurez le runner :

```powershell
.\config.cmd --url https://github.com/moramous-prog/taskflow-devops `
  --token <TOKEN> `
  --name taskflow-runner `
  --labels taskflow-deploy `
  --work _work `
  --unattended
```

> Le jeton d'enregistrement est temporaire (valable environ 1 heure) et ne doit jamais être commité.

## 4. Démarrer le runner

```powershell
.\run.cmd
```

Laisser cette fenêtre ouverte : le runner doit être en ligne (statut **Idle** dans GitHub) pour prendre en charge le job `deploy`.

> Le runner doit tourner dans la session de l'utilisateur qui a lancé Docker Desktop, afin de pouvoir communiquer avec le moteur Docker.

### Installation optionnelle en tant que service Windows

Pour un démarrage automatique (nécessite un shell administrateur) :

```powershell
.\svc.cmd install
.\svc.cmd start
```

## 5. Vérifier le fonctionnement

- GitHub → **Settings → Actions → Runners** : le runner `taskflow-runner` apparaît **Idle** avec les labels `self-hosted`, `Windows`, `X64`, `taskflow-deploy`.
- Pousser un commit sur `main` : les jobs `lint`, `test`, `image`, `publish` puis `deploy` s'enchaînent.
- Après le job `deploy` :

```powershell
docker compose -f docker-compose.prod.yml --env-file .env.deploy ps
Invoke-RestMethod http://localhost:8010/health
```

## 6. Dépannage

| Problème | Cause probable | Solution |
|---|---|---|
| Job `deploy` en attente indéfiniment | Runner hors ligne ou labels différents | Vérifier `run.cmd` et le label `taskflow-deploy` |
| `unauthorized` lors du `docker pull` | Package GHCR privé / jeton expiré | Le job se connecte avec `GITHUB_TOKEN` ; vérifier `permissions: packages: read` |
| `pwsh` introuvable | PowerShell 7 absent du PATH de la session runner | Installer PowerShell 7 ou lancer le runner depuis un shell où `pwsh` est disponible |
| Port 8010 déjà utilisé | Stack de développement encore démarrée | `docker compose down` puis relancer le déploiement |
| Conteneur `db` en échec d'authentification | Volume PostgreSQL existant avec un autre mot de passe | Conserver le même `POSTGRES_PASSWORD` ou supprimer le volume (`docker compose -f docker-compose.prod.yml down -v`) |
| Smoke test en échec | Application pas encore prête | Le job réessaie pendant 60 s puis affiche les 50 dernières lignes de logs de `app` |
