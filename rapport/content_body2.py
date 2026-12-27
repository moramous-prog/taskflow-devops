# -*- coding: utf-8 -*-
"""Sections 5 à 7 et bibliographie du rapport TaskFlow."""
import docx_kit as K


# ====================================================================== 5. CI/CD
def section_ci_cd():
    K.h1("5. Mise en œuvre de l'intégration et du déploiement continus")

    K.h2("5.1 Déclencheurs et structure du workflow")
    K.par(
        "Tout le pipeline est décrit dans un fichier unique, `.github/workflows/ci-cd.yml`, "
        "versionné avec le code. Le workflow se déclenche sur trois événements : un `push` "
        "sur `main`, une `pull_request` visant `main`, ou un lancement manuel "
        "(`workflow_dispatch`). Les modifications limitées à `docs/**`, `livrables/**`, "
        "`rapport/**` ou aux fichiers Markdown sont ignorées grâce à `paths-ignore`, afin "
        "qu'une mise à jour de documentation ne provoque ni build ni redéploiement. La "
        "directive `concurrency` regroupe les exécutions par workflow et par référence et "
        "annule l'exécution précédente encore en cours (`cancel-in-progress: true`). Les "
        "permissions par défaut sont réduites à `contents: read` [6].",
        space_after=3)
    K.code_block([
        "on:",
        "  push:",
        "    branches: [main]",
        "    paths-ignore: [\"docs/**\", \"livrables/**\", \"rapport/**\", \"**.md\"]",
        "  pull_request:",
        "    branches: [main]",
        "  workflow_dispatch:",
        "",
        "permissions:",
        "  contents: read",
        "",
        "concurrency:",
        "  group: ${{ github.workflow }}-${{ github.ref }}",
        "  cancel-in-progress: true",
    ], label=".github/workflows/ci-cd.yml — déclencheurs, permissions et concurrence", size=7.2)
    K.par(
        "Cinq jobs s'enchaînent strictement par la clé `needs` : `lint` → `test` → `image` → "
        "`publish` → `deploy`. Les quatre premiers s'exécutent sur un runner hébergé par "
        "GitHub (`ubuntu-latest`) ; le dernier s'exécute sur le runner self-hosted de la "
        "machine de déploiement, ciblé par le label `taskflow-deploy` [17]. La figure 5 "
        "résume ce chaînage et le tableau 11 précise le rôle, les conditions et le résultat "
        "de chaque job lors du run #3 (commit `09e16d2`).",
        space_after=3)
    K.figure("fig_pipeline.png", 17.0,
             "Le pipeline CI/CD de TaskFlow : cinq jobs séquentiels, du lint au déploiement "
             "continu, et leurs durées réelles lors du run #3 (4 min 35 s).")

    K.table_caption("Les cinq jobs du workflow CI/CD et leur résultat lors du run #3")
    K.make_table(
        ["Job", "Runner", "Condition", "Étapes clés", "Résultat (run #3)"],
        [
            ["**1. `lint`**", "`ubuntu-latest`", "Toujours",
             "`checkout` ; `setup-python` (cache pip) ; `pip install -r requirements-dev.txt` ; "
             "`ruff check .` ; `ruff format --check .`",
             "**17 s** — All checks passed ; 14 fichiers conformes"],
            ["**2. `test`**", "`ubuntu-latest` + service `postgres:16-alpine`",
             "Après `lint`",
             "Service PostgreSQL 16 (healthcheck `pg_isready`) ; `pytest --cov=app "
             "--cov-report=term-missing --cov-report=xml --cov-fail-under=85` ; artefact "
             "`coverage-xml` `if: always()`",
             "**30 s** — 37 passed ; couverture **98,15 %**"],
            ["**3. `image`**", "`ubuntu-latest`", "Après `test`",
             "Buildx (cache GHA) ; build `taskflow:ci` ; `trivy image --severity "
             "CRITICAL,HIGH --ignore-unfixed` ; affichage et artefact `trivy-report`",
             "**43 s** — image construite ; 0 vulnérabilité"],
            ["**4. `publish`**", "`ubuntu-latest`", "`push` sur `main` uniquement ; après `image`",
             "`docker/login-action` sur GHCR ; `metadata-action` (`type=sha,format=long` et "
             "`latest`) ; `build-push-action` ; `packages: write`",
             "**28 s** — image poussée (308 Mo)"],
            ["**5. `deploy`**", "`self-hosted`, `Windows`, `X64`, `taskflow-deploy`",
             "`push` sur `main` uniquement ; après `publish`",
             "Login GHCR ; génération de `.env.deploy` ; `docker compose pull app` puis "
             "`up -d --remove-orphans` ; smoke test `/health` ; `compose ps` `if: always()`",
             "**120 s** — conteneurs `healthy` ; smoke test OK"],
        ],
        widths=[1.55, 2.55, 2.55, 6.05, 4.3], font_size=7.1,
        align=["l", "l", "l", "l", "l"], first_col_bold=False, keep_together=False)
    K.par(
        "La figure 6 décompose la durée du run #3. La somme des cinq jobs (17 + 30 + 43 + "
        "28 + 120 = 238 s) laisse un écart d'environ 37 s avec les 4 min 35 s annoncées par "
        "GitHub : cet écart correspond au démarrage du workflow, aux transitions entre "
        "jobs et à la collecte des artefacts. Le job de déploiement (120 s, dont 41 s de "
        "récupération du code et 27 s de nettoyage sur le runner Windows) et le build (43 s) "
        "sont les postes les plus coûteux, devant les tests (30 s, dont 1,12 s d'exécution "
        "de pytest) et la publication (28 s). À l'échelle d'un projet étudiant, ce temps "
        "reste compatible avec un enchaînement fluide ; pour une équipe, la mise en cache "
        "de l'image et la parallélisation des jobs `lint` et `test` constitueraient les "
        "premiers leviers.",
        space_after=3)
    K.figure("fig_pipeline_timeline.png", 17.0,
             "Décomposition temporelle du run #3 (commit 09e16d2) : cinq jobs séquentiels "
             "totalisant 238 s, complétés par environ 37 s de files d'attente et de transitions.")

    K.h2("5.2 Job 1 — lint et formatage avec Ruff")
    K.par(
        "Le job `lint` installe Python 3.12 et les dépendances de développement, puis "
        "exécute `ruff check .` et `ruff format --check .`. La configuration est centralisée "
        "dans `pyproject.toml` : longueur de ligne 100, cible `py312`, familles de règles "
        "`E`, `F`, `I`, `B`, `UP` et `SIM` (pycodestyle, pyflakes, isort, bugbear, "
        "pyupgrade, flake8-simplify), avec une seule exception documentée (`B008`, tolérée "
        "pour l'idiome `Depends()` de FastAPI). Le job échoue à la moindre alerte ou au "
        "moindre fichier mal formaté, ce qui garantit un style homogène avant même de lancer "
        "les tests. En local, les mêmes commandes sont reproductibles avec l'environnement "
        "virtuel du projet [7].",
        space_after=5)

    K.h2("5.3 Job 2 — tests automatisés et couverture sur PostgreSQL 16")
    K.par(
        "Le job `test` démarre un **service conteneurisé PostgreSQL 16** (`postgres:16-alpine`) "
        "avec un healthcheck `pg_isready` (intervalle 5 s, 10 tentatives), puis exécute "
        "pytest avec les rapports de couverture terminaux et XML et le seuil bloquant "
        "`--cov-fail-under=85`. La variable `DATABASE_URL` pointe vers le service "
        "(`postgresql+psycopg://taskflow:taskflow@localhost:5432/taskflow_test`) et "
        "`APP_ENV=test` active le comportement de test de l'application. Les 37 tests "
        "couvrent la santé (`test_health.py`, 4 tests) et le cycle de vie complet des tâches "
        "(`test_tasks.py`, 33 tests) : création, validation, lecture, filtres, recherche, "
        "mise à jour partielle, suppression, statistiques et présence de l'interface "
        "statique [8].",
        space_after=5)
    K.par(
        "En intégration continue, l'exécution sur PostgreSQL 16 valide le comportement réel "
        "du couple SQLAlchemy/psycopg (types, contraintes, transactions) avec **37 tests "
        "réussis en 1,12 s** et une couverture de **98,15 %** (216 instructions, 4 non "
        "couvertes). Les quatre instructions manquées se trouvent dans `app/database.py` : "
        "l'usine `create_db_engine()` y choisit sa configuration selon l'URL, et la branche "
        "SQLite (lignes 19 à 27 : `connect_args`, `StaticPool`, moteur fichier) n'est jamais "
        "exécutée lorsque `DATABASE_URL` pointe vers PostgreSQL. En local, où les tests "
        "tournent sur SQLite en mémoire, ce sont au contraire la branche SQLite fichier et "
        "la branche PostgreSQL (lignes 27 et 28) qui restent inatteignables, d'où un taux "
        "de 99,07 %. Le rapport `coverage.xml` est publié comme artefact même en cas "
        "d'échec (`if: always()`), ce qui facilite le diagnostic.",
        space_after=5)
    K.par(
        "La figure 7 situe les 37 tests dans la stratégie de vérification globale. Ils "
        "constituent la barrière de gauche (*shift left*), complétée en aval par le smoke "
        "test de déploiement et, en continu, par les sondes de santé Docker et "
        "PostgreSQL. Chaque niveau produit une preuve distincte : rapport de couverture "
        "XML pour les tests, journal du job pour le smoke test, état des conteneurs pour "
        "les sondes. Les tests sont des tests d'intégration d'API : ils traversent la "
        "couche HTTP FastAPI, la validation Pydantic, le routeur et la base de données, "
        "sans *mock* ni *monkeypatch*, ce qui explique une couverture élevée avec un "
        "nombre de tests relativement faible.",
        space_after=3)
    K.figure("fig_test_strategy.png", 17.0,
             "Les trois niveaux de vérification de TaskFlow, leur fréquence et la preuve "
             "archivée associée à chacun.")
    K.par(
        "La répartition des 29 fonctions de `test_tasks.py` — 33 cas avec les deux tests "
        "paramétrés — suit les fonctionnalités de l'API : création (cas minimal, complet, "
        "normalisation des espaces, champs invalides), lecture et filtres (statut, "
        "priorité, recherche plein texte, combinaisons), mise à jour partielle "
        "(effacement de champs optionnels, refus de `null` sur les champs obligatoires, "
        "titre vide), suppression et statistiques. Les cas d'erreur sont testés au même "
        "titre que les cas nominaux — validation refusée (422), ressources inconnues "
        "(404), filtres invalides — afin de vérifier les contrats documentés par OpenAPI.",
        space_after=5)
    K.figure("fig_ci_coverage.png", 17.0,
             "Couverture par module lors du run #3 : sept modules à 100 %, seul "
             "app/database.py reste à 83 % (branche SQLite non exercée en CI).")
    K.par(
        "La figure 8 détaille la couverture par module. `app/routers/tasks.py` (69 "
        "instructions), `app/schemas.py` (61) et `app/main.py` (27) sont intégralement "
        "exercés ; `app/database.py` plafonne à 83 % car les lignes 19 à 27 ne sont "
        "évaluées qu'avec une `DATABASE_URL` SQLite, alors que la CI cible PostgreSQL. "
        "Cet écart est un choix de test assumé : la branche SQLite en mémoire est couverte "
        "en local (99,07 %) et la branche PostgreSQL en CI (98,15 %), seule la création "
        "du moteur SQLite fichier (ligne 27) n'étant exercée dans aucun des deux "
        "environnements. Avec un seuil bloquant fixé à 85 %, la couverture globale de "
        "98,15 % conserve une marge de 13 points.",
        space_after=5)

    K.h2("5.4 Job 3 — build Docker et analyse de sécurité avec Trivy")
    K.par(
        "Le job `image` construit l'image `taskflow:ci` avec Docker Buildx et un cache "
        "GitHub Actions (`type=gha`, `mode=max`), puis l'analyse avec **Trivy** [12] en ne "
        "retenant que les sévérités `CRITICAL` et `HIGH` et en ignorant les vulnérabilités "
        "non corrigées (`ignore-unfixed: true`). Le rapport est affiché dans le journal, "
        "publié comme artefact `trivy-report` et le job reste vert (`exit-code: \"0\"`) : le "
        "scan joue un rôle d'alerte et de traçabilité, sans bloquer la livraison. Sur le run "
        "#3, les **26 cibles** analysées (l'image Debian 13.8 et 25 paquets Python de "
        "l'environnement virtuel) ne présentent **aucune vulnérabilité CRITICAL ou HIGH** et "
        "aucun secret détecté.",
        space_after=5)
    K.par(
        "L'image elle-même applique une construction **multi-étapes** : un étage *builder* "
        "crée un environnement virtuel `/opt/venv` à partir de `requirements.txt` ; l'étage "
        "*runtime*, basé sur `python:3.12-slim`, ne copie que `/opt/venv` et le dossier "
        "`app/`, crée un utilisateur système `app` et l'active avec `USER app`. Aucun "
        "compilateur ni outil de test n'est embarqué, ce qui limite la surface d'attaque et "
        "aboutit à une image de **308 Mo**. Le conteneur expose le port 8000, déclare un "
        "`HEALTHCHECK` qui interroge `http://127.0.0.1:8000/health` toutes les 15 s et "
        "démarre Uvicorn comme processus principal [9].",
        space_after=5)

    K.h2("5.5 Job 4 — publication de l'image sur GitHub Container Registry")
    K.par(
        "Le job `publish` ne s'exécute que pour un `push` sur `main` (la condition exclut "
        "les pull requests). Il reçoit la permission `packages: write`, s'authentifie auprès "
        "de `ghcr.io` avec le `GITHUB_TOKEN` éphémère fourni par GitHub, puis génère deux "
        "tags avec `docker/metadata-action` : `sha-<SHA complet du commit>` et `latest` [13]. "
        "L'image est reconstruite avec le même cache GHA et poussée dans "
        "`ghcr.io/moramous-prog/taskflow-devops`. Le tag `sha-09e16d2d66aa288b90ce9ad810f25c5d45ed81b0` "
        "identifie de façon immuable l'image correspondant au commit déployé, tandis que "
        "`latest` reste une étiquette de commodité. Le job suivant consomme explicitement "
        "le tag SHA, jamais `latest`.",
        space_after=5)

    K.h2("5.6 Job 5 — déploiement continu sur runner self-hosted")
    K.par(
        "Le job `deploy` s'exécute sur le **runner self-hosted** `taskflow-runner`, installé "
        "sur la machine Windows de déploiement et enregistré avec les labels `self-hosted`, "
        "`Windows`, `X64` et `taskflow-deploy`. Il récupère le code, s'authentifie sur GHCR, "
        "puis génère un fichier `.env.deploy` éphémère (UTF-8 sans BOM) contenant "
        "`IMAGE_TAG=ghcr.io/…:sha-<commit>`, les identifiants PostgreSQL (issus du secret "
        "`POSTGRES_PASSWORD`, avec repli de développement) et `APP_PORT=8010`. Il tire "
        "ensuite la seule image `app`, recrée la stack `taskflow-prod` avec "
        "`docker compose -f docker-compose.prod.yml --env-file .env.deploy up -d "
        "--remove-orphans`, puis exécute un **smoke test** : jusqu'à 20 tentatives espacées "
        "de 3 s sur `http://localhost:8010/health`. Si le statut n'est pas `ok`, les 50 "
        "dernières lignes des journaux du conteneur sont affichées et le job échoue ; sinon "
        "le message « Application déployée et en bonne santé » est écrit dans le journal. "
        "L'état des conteneurs (`docker compose ps`) est collecté systématiquement [10], [17].",
        space_after=5)
    K.par(
        "La stack de production repose sur deux services : `db` (`postgres:16-alpine`, "
        "volume persistant `taskflow_prod_db_data`, healthcheck `pg_isready`, redémarrage "
        "`unless-stopped`) et `app` (image GHCR épinglée par `${IMAGE_TAG:?…}`, port hôte "
        "`${APP_PORT:-8010}` vers le port 8000, `depends_on: db: condition: service_healthy`). "
        "Un réseau pont dédié `taskflow-net` isole les échanges entre l'application et la "
        "base ; la base n'est jamais publiée sur l'hôte. La même logique s'applique au "
        "fichier de développement, avec un nom de projet distinct (`taskflow-dev`) et une "
        "image construite localement.",
        space_after=4)

    K.h2("5.7 Extraits de configuration du workflow")
    K.par(
        "Deux extraits du workflow éclairent la mise en œuvre. Le premier montre le job "
        "`test` : déclaration du service PostgreSQL, variables d'environnement, commande "
        "pytest et publication de l'artefact. Le second isole le smoke test du job "
        "`deploy`, dont la boucle de nouvelle tentative transforme un simple redémarrage "
        "en vérification bloquante.",
        space_after=3)
    K.code_block([
        "  test:",
        "    name: \"2. Tests (pytest + PostgreSQL)\"",
        "    runs-on: ubuntu-latest",
        "    needs: lint",
        "    services:",
        "      postgres:",
        "        image: postgres:16-alpine",
        "        env:",
        "          POSTGRES_USER: taskflow",
        "          POSTGRES_PASSWORD: taskflow",
        "          POSTGRES_DB: taskflow_test",
        "        ports:",
        "          - 5432:5432",
        "        options: >-",
        "          --health-cmd \"pg_isready -U taskflow -d taskflow_test\"",
        "          --health-interval 5s",
        "          --health-timeout 5s",
        "          --health-retries 10",
        "    env:",
        "      DATABASE_URL: postgresql+psycopg://taskflow:taskflow@localhost:5432/taskflow_test",
        "      APP_ENV: test",
        "    steps:",
        "      # ... checkout, setup-python (cache pip) et installation des dépendances",
        "      - name: Lancer les tests avec couverture",
        "        run: pytest --cov=app --cov-report=term-missing --cov-report=xml --cov-fail-under=85",
        "",
        "      - name: Publier le rapport de couverture",
        "        if: always()",
        "        uses: actions/upload-artifact@v7",
        "        with:",
        "          name: coverage-xml",
        "          path: coverage.xml",
        "          if-no-files-found: warn",
    ], label=".github/workflows/ci-cd.yml — job test (extrait)", size=6.8)
    K.code_block([
        "      - name: Smoke test (santé de l'application)",
        "        shell: pwsh",
        "        run: |",
        "          $url = \"http://localhost:8010/health\"",
        "          $healthy = $false",
        "          for ($i = 0; $i -lt 20; $i++) {",
        "            try {",
        "              $response = Invoke-RestMethod -Uri $url -TimeoutSec 3",
        "              if ($response.status -eq \"ok\") { $healthy = $true; break }",
        "            } catch {",
        "              Start-Sleep -Seconds 3",
        "            }",
        "          }",
        "          if (-not $healthy) {",
        "            docker compose -f docker-compose.prod.yml --env-file .env.deploy logs app --tail 50",
        "            throw \"Smoke test échoué : $url ne répond pas correctement\"",
        "          }",
        "          Write-Host \"Application déployée et en bonne santé : $url\"",
    ], label=".github/workflows/ci-cd.yml — job deploy, étape de smoke test (extrait)", size=6.8)

    K.h2("5.8 Sécurité, secrets et permissions du pipeline")
    K.par(
        "Les principes du DevSecOps décrits à la section 2.7 se traduisent par des "
        "réglages concrets dans le workflow et les fichiers Compose. Atteindre un juste "
        "équilibre entre automatisation et sécurité revient à choisir, pour chaque "
        "ressource, le privilège minimal et la preuve associée [25]. Le tableau 12 "
        "récapitule ces réglages.",
        space_after=3)
    K.table_caption("Secrets, permissions et contrôles de sécurité dans le pipeline")
    K.make_table(
        ["Élément", "Risque visé", "Réglage retenu", "Portée / limite"],
        [
            ["Permissions du workflow", "Jeton trop permissif",
             "`contents: read` au niveau global ; `packages: write` ajouté au seul job "
             "`publish`.",
             "Les jobs `lint`, `test` et `image` ne peuvent pas écrire dans le dépôt ni dans GHCR."],
            ["`GITHUB_TOKEN`", "Jeton longue durée ou secret à gérer",
             "Jeton éphémère fourni par GitHub, révoqué à la fin du job ; utilisé pour GHCR.",
             "Aucun Personal Access Token stocké dans le dépôt."],
            ["`POSTGRES_PASSWORD`", "Mot de passe en clair",
             "Secret GitHub optionnel, avec repli `taskflow_dev_password` pour la "
             "démonstration ; écrit dans `.env.deploy` sur le runner.",
             "Le repli doit être remplacé en production réelle ; `.env.deploy` est ignoré par Git."],
            ["`.env.deploy`", "Fuite de configuration",
             "Généré à chaque déploiement en UTF-8 sans BOM, dans le dossier de travail du runner.",
             "Fichier éphémère, non versionné, recréé à chaque run."],
            ["Actions tierces", "Action compromise",
             "Actions officielles (`actions/*`, `docker/*`, `aquasecurity/*`), versions "
             "majeures épinglées.",
             "Épinglage par SHA non fait ; Dependabot non activé."],
            ["Image de base et dépendances", "Vulnérabilité connue",
             "`python:3.12-slim` et `postgres:16-alpine` ; versions Python figées ; scan "
             "Trivy à chaque build.",
             "Scan informatif (non bloquant) ; pas de renouvellement automatique des images."],
            ["Secrets dans le code", "Fuite de credentials",
             "Aucun secret dans l'historique Git ; `.env.example` documentaire ; "
             "`.gitignore` et `.dockerignore`.",
             "Un contrôle automatisé (`gitleaks`) renforcerait la prévention."],
        ],
        widths=[2.7, 2.6, 6.6, 5.1], font_size=7.1, align=["l", "l", "l", "l"],
        first_col_bold=True, keep_together=False)

    K.h2("5.9 Performances du pipeline et leviers d'optimisation")
    K.par(
        "Le run #3 s'exécute en 4 min 35 s. Ce temps est dominé par le job de déploiement "
        "(120 s), lui-même porté par les opérations Git du runner Windows (41 s de "
        "récupération du code et 27 s de nettoyage), puis par le build (43 s) et les tests "
        "(30 s, dont 1,12 s d'exécution de pytest) ; la publication prend 28 s et le lint "
        "17 s. Plusieurs mécanismes contribuent déjà à la maîtrise de ce temps : le cache "
        "pip de `setup-python`, le cache Buildx `type=gha,mode=max` partagé entre les jobs "
        "`image` et `publish`, la directive `concurrency` qui annule les exécutions "
        "obsolètes, et `paths-ignore` qui évite tout pipeline pour la documentation. Les "
        "gains restants sont identifiables : exécuter `lint` et `test` en parallèle (le "
        "lint n'est pas une condition nécessaire aux tests), limiter la matrice à la seule "
        "version Python 3.12, ou conserver l'image entre les jobs via un artefact OCI "
        "plutôt que de la reconstruire. Ces optimisations n'ont pas été retenues pour "
        "préserver la lisibilité d'un enchaînement strictement séquentiel, plus simple à "
        "expliquer, mais elles réduiraient encore le délai de mise en production.",
        space_after=4)


# ====================================================================== 6. CAPTURES
def section_screenshots():
    K.h1("6. Captures d'écran commentées")

    K.par(
        "Cette section rassemble les captures prises lors du run #3 du pipeline "
        "(27 décembre 2026, commit `09e16d2`, run GitHub Actions n° 52122109221). Ce run a "
        "été déclenché manuellement par `workflow_dispatch` après la réécriture de "
        "l'identité des commits (section 4.1). Les pages publiques des jobs affichent les "
        "étapes et leurs statuts ; les journaux détaillés exigent une authentification et "
        "ont été extraits via l'API GitHub. Les cadres sombres (figures 12, 14 et 16) "
        "restituent ces extraits réels sous forme de terminal pour les rendre lisibles dans "
        "le rapport.",
        space_after=4)
    K.par(
        "Les captures de l'interface web et de la documentation OpenAPI ont été prises "
        "avec un navigateur piloté (Playwright) sur l'application déployée ; les pages "
        "GitHub sont des captures d'écran directes ; les extraits de journaux proviennent "
        "de l'API GitHub pour le run n° 52122109221 et sont restitués dans des cadres "
        "monospace. Chaque capture est rattachée au même commit `09e16d2`, ce qui garantit "
        "la cohérence de l'ensemble.",
        space_after=4)

    K.h2("6.1 Application et documentation de l'API")
    K.figure_pair("shot:01_application.png", "shot:09_swagger.png", 17.0,
                  "À gauche : l'interface web TaskFlow servie sur http://localhost:8010 "
                  "(8 tâches, 4 terminées, progression 50 %). À droite : la documentation "
                  "OpenAPI interactive (Swagger UI) générée automatiquement sur /docs.",
                  space_before=2)
    K.par(
        "L'interface web et la documentation OpenAPI sont servies par la même application "
        "FastAPI déployée dans le conteneur. La page d'accueil présente les indicateurs "
        "globaux, le formulaire de création et la liste filtrable des tâches ; Swagger UI "
        "expose les sept endpoints REST et les schémas Pydantic (`TaskCreate`, `TaskList`, "
        "`TaskPriority`, `HealthResponse`).",
        space_after=4)

    K.h2("6.2 Vue d'ensemble du pipeline")
    K.figure("shot:02_pipeline_global.png", 15.6,
             "Page « Summary » du run #3 : cinq jobs verts (17 s, 30 s, 43 s, 28 s, 120 s), "
             "durée totale 4 min 35 s et quatre artefacts publiés.")
    K.par(
        "Le graphe du workflow montre le chaînage effectif des cinq jobs et les quatre "
        "artefacts produits : `coverage-xml` (1,07 Ko), `trivy-report` (847 o) et deux "
        "archives `dockerbuild` (33,1 Ko et 45,9 Ko) contenant les métadonnées de build et "
        "de cache. Le déploiement (job 5) est le seul à porter l'environnement `production` "
        "et l'URL `http://localhost:8010`.",
        space_after=4)

    K.h2("6.3 Lint et tests automatisés")
    K.figure_pair("shot:03_lint.png", "shot:04_tests.png", 17.0,
                  "Jobs 1 et 2 : vérification du code et du formatage avec Ruff, puis tests "
                  "pytest avec couverture sur un service PostgreSQL 16.", space_before=2)
    K.figure("shot:10_terminal_tests.png", 12.2,
             "Extrait du journal du job Tests (run #3) : 37 tests réussis en 1,12 s, "
             "couverture 98,15 % (216 instructions, 4 manquées) et seuil de 85 % atteint.")
    K.par(
        "Le job de lint (17 s) enchaîne `ruff check` et `ruff format --check` sur les "
        "14 fichiers Python du dépôt : aucune alerte, aucun reformatage nécessaire. Le job "
        "de tests (30 s) démarre PostgreSQL 16, installe les dépendances puis collecte "
        "37 tests : `test_health.py` (4 tests) et `test_tasks.py` (33 tests) passent "
        "intégralement. Seul `app/database.py` reste sous 100 % (83 %) : les lignes 19 à 27 "
        "correspondent à la branche SQLite de `create_db_engine()`, non sollicitée lorsque "
        "la CI pointe vers PostgreSQL.",
        space_after=4)

    K.h2("6.4 Build, scan de sécurité et publication")
    K.figure_pair("shot:05_build_trivy.png", "shot:06_publish.png", 17.0,
                  "Jobs 3 et 4 : construction de l'image Docker, scan Trivy et publication "
                  "de l'image sur GitHub Container Registry.", space_before=2)
    K.figure_pair("shot:11_terminal_trivy.png", "shot:08_ghcr.png", 17.0,
                  "À gauche : rapport Trivy du run #3 (26 cibles, 0 vulnérabilité "
                  "CRITICAL/HIGH, 0 secret). À droite : page GHCR du paquet `taskflow-devops` "
                  "avec la version `latest` étiquetée `sha-09e16d2…`.",
                  space_before=2)
    K.par(
        "Le job de build et de scan (43 s) construit l'image à partir du cache GHA puis "
        "exécute `trivy image --severity CRITICAL,HIGH --ignore-unfixed taskflow:ci` : les "
        "26 cibles (Debian 13.8 et 25 paquets Python) sont propres. Le job de publication "
        "(28 s) génère les tags à partir du SHA du commit et pousse l'image ; la page du "
        "registre confirme la présence de la version `sha-09e16d2d66aa288b90ce9ad810f25c5d45ed81b0` "
        "(étiquetée `latest`), celle que le déploiement tire ensuite.",
        space_after=4)

    K.h2("6.5 Déploiement continu et vérifications sur la machine cible")
    K.figure("shot:07_deploy.png", 15.2,
             "Job 5 « Déploiement (runner self-hosted) » : connexion GHCR, préparation du "
             "fichier de déploiement, redémarrage de la stack, smoke test et état des "
             "conteneurs.")
    K.figure("shot:12_terminal_deploy.png", 16.4,
             "Vérifications sur la machine de déploiement : conteneurs `taskflow-prod-app-1` "
             "et `taskflow-prod-db-1` en état `healthy`, image `sha-09e16d2…` (308 Mo), "
             "réponse de `/health` et statistiques renvoyées par l'API.")
    K.par(
        "Le job de déploiement (120 s) s'exécute sur le runner Windows : il prépare "
        "`.env.deploy`, tire l'image correspondant au commit, recrée la stack et vérifie "
        "`GET /health`, qui renvoie `{\"status\":\"ok\",\"database\":\"ok\",\"version\":\"1.0.0\"}`. "
        "La récupération du code et son nettoyage par `actions/checkout` (41 s et 27 s) "
        "expliquent l'essentiel de la durée sur ce runner, le tirage de l'image, la "
        "recréation de la pile et le smoke test ne prenant ensemble qu'une douzaine de "
        "secondes. Les conteneurs `taskflow-prod-app-1` (port 8010 → 8000) et "
        "`taskflow-prod-db-1` sont tous deux `healthy` ; l'API `/api/stats` confirme les "
        "données injectées (8 tâches, 4 terminées, taux de 50 %). Le déploiement est donc "
        "vérifié de bout en bout : image, conteneurs, santé applicative et réponse métier.",
        space_after=4)


# ====================================================================== 7. BILAN
def section_bilan():
    K.h1("7. Résultats, difficultés et conclusion")

    K.h2("7.1 Résultats d'ensemble")
    K.par(
        "Le tableau de bord du run #3 résume la performance de la chaîne. Quatre "
        "indicateurs synthétisent le résultat obtenu :",
        space_after=4)
    K.key_cards([
        ("5 / 5", "jobs réussis (run #3)", K.TEAL, "F0FDFA"),
        ("37", "tests réussis — 0 échec", K.BLUE, "EFF6FF"),
        ("98,15 %", "couverture en CI (seuil 85 %)", K.AMBER, "FFFBEB"),
        ("4 min 35 s", "durée totale du pipeline", K.NAVY2, "F1F5F9"),
    ])
    K.par(
        "Le run #3 (commit `09e16d2`, déclenché par `workflow_dispatch` après la "
        "réécriture de l'identité des commits) a validé la chaîne de bout en bout avec "
        "5 jobs sur 5 verts. Les barrières de qualité fixées dans le workflow sont toutes "
        "franchies avec une marge confortable, comme le récapitule le tableau 13.",
        space_after=3)
    K.table_caption("Barrières de qualité et résultats observés lors du run #3")
    K.make_table(
        ["Barrière de qualité", "Outil / règle", "Seuil", "Résultat observé"],
        [
            ["Style et formatage", "`ruff check .` ; `ruff format --check .`",
             "0 erreur, 0 fichier non formaté",
             "**All checks passed** ; 14 fichiers conformes (17 s)"],
            ["Tests automatisés", "pytest sur service `postgres:16-alpine`",
             "37 tests réussis, 0 échec", "**37 passed** en 1,12 s (job de 30 s)"],
            ["Couverture de code", "pytest-cov (`--cov-fail-under=85`)", "≥ 85 %",
             "**98,15 %** — 216 instructions, 4 manquées"],
            ["Sécurité de l'image", "Trivy, `CRITICAL`/`HIGH`, `ignore-unfixed`",
             "0 vulnérabilité critique ou haute",
             "**0 vulnérabilité** sur 26 cibles ; 0 secret"],
            ["Santé après déploiement", "Smoke test HTTP `GET /health`",
             "`status = ok` sous 60 s",
             "**{\"status\":\"ok\",\"database\":\"ok\",\"version\":\"1.0.0\"}**"],
        ],
        widths=[2.7, 4.2, 3.5, 6.6], font_size=7.6,
        align=["l", "l", "l", "l"], first_col_bold=True, keep_together=True)
    K.par(
        "Au-delà des chiffres, la chaîne satisfait les objectifs fixés en introduction : "
        "l'image publiée est exactement celle qui a été testée et scannée, son tag SHA "
        "assure la traçabilité entre un commit, un artefact et un déploiement, et le smoke "
        "test transforme le déploiement en opération **vérifiée** plutôt qu'en simple "
        "redémarrage. Rapportés aux métriques DORA [2], [18], ces résultats donnent un délai "
        "de mise en production d'environ 4 min 35 s après le déclenchement, une fréquence "
        "de déploiement égale à chaque commit sur `main`, un taux d'échec nul sur le run "
        "observé et une restauration potentielle par simple redéploiement de l'image "
        "précédente (le tag SHA la rendant rejouable). Le tableau 14 confronte ces quatre "
        "indicateurs à leurs valeurs observées.",
        space_after=3)
    K.table_caption("Métriques DORA et valeurs observées sur le projet")
    K.make_table(
        ["Métrique DORA", "Définition", "Valeur observée", "Interprétation"],
        [
            ["Fréquence de déploiement", "Nombre de mises en production par unité de temps",
             "1 déploiement par commit sur `main` (run #3 vert le 27/12/2026)",
             "Automatique et immédiat après validation."],
            ["Délai de mise en production", "Temps entre le commit et le service en production",
             "≈ 4 min 35 s (run #3)",
             "Très court à l'échelle d'un projet unique."],
            ["Taux d'échec des changements", "Part des déploiements causant une dégradation",
             "0 % sur le run #3 observé",
             "Échantillon réduit, qui ne préjuge pas de la suite."],
            ["Temps de restauration (MTTR)", "Temps pour rétablir le service",
             "Non mesuré ; redéploiement du tag SHA précédent possible en quelques minutes",
             "Pas d'incident réel ni de procédure de retour arrière testée."],
        ],
        widths=[2.9, 4.2, 4.8, 5.1], font_size=7.3, align=["l", "l", "l", "l"],
        first_col_bold=True, keep_together=True)
    K.par(
        "Deux indicateurs restent donc à consolider : le taux d'échec, calculé sur un "
        "échantillon d'un run seulement, et le temps de restauration, qui suppose "
        "d'avoir testé un retour arrière. Le tag SHA constitue la brique technique qui "
        "rendrait ce retour immédiat : il suffit de rejouer le déploiement avec l'image "
        "précédente.",
        space_after=4)

    K.h2("7.2 Difficultés rencontrées et solutions")
    K.par(
        "Plusieurs obstacles concrets ont dû être levés pendant la mise en œuvre. Le "
        "tableau 15 les relie à la solution retenue et à l'enseignement qui en découle.",
        space_after=3)
    K.table_caption("Difficultés rencontrées, solutions mises en œuvre et enseignements")
    K.make_table(
        ["Difficulté", "Symptôme", "Solution mise en œuvre", "Enseignement"],
        [
            ["Ports déjà occupés", "8000, 8080, 8501, 9090 et 3000 sont utilisés par "
             "d'autres services locaux.",
             "Exposition sur le port hôte **8010** via `APP_PORT`, port conteneur 8000 "
             "inchangé.", "Rendre le port paramétrable au lieu de le figer."],
            ["Runner et Docker Desktop", "Un service Windows ne voit pas immédiatement le "
             "moteur Docker de la session utilisateur.",
             "Runner lancé dans la session interactive, label `taskflow-deploy`, "
             "vérification « Listening for Jobs » et guide `docs/RUNNER.md`.",
             "Un runner self-hosted dépend étroitement de son hôte."],
            ["Documentation qui redéploie", "Chaque commit sur `docs/` ou `*.md` relançait "
             "build, publication et déploiement.",
             "`paths-ignore` sur `docs/**`, `livrables/**`, `rapport/**` et `**.md` "
             "(commit `09e16d2`).", "Le périmètre de déclenchement fait partie du pipeline."],
            ["Identité Git mal rattachée", "Commits attribués à un autre compte GitHub que "
             "le propriétaire du dépôt.",
             "Réécriture de l'auteur et du committer (`git filter-branch`) vers "
             "`258474545+moramous-prog@users.noreply.github.com`, force-push, nettoyage des "
             "runs et versions GHCR obsolètes, puis run #3 de référence.",
             "Configurer `user.name` et `user.email` dès l'initialisation du dépôt."],
            ["Secrets et identité", "Jeton d'enregistrement du runner temporaire ; aucun "
             "secret ne doit entrer dans Git.",
             "`GITHUB_TOKEN` éphémère, permissions minimales, `.env.deploy` généré à chaque "
             "job et ignoré par `.gitignore` et `.dockerignore`.",
             "Le moindre privilège s'applique aussi à la CI."],
            ["Encodage et fins de ligne", "Commentaire corrompu dans `.gitignore`, affichage "
             "console Windows dégradé.",
             "Fichiers réécrits en UTF-8, `core.autocrlf false`, contrôle automatisé des "
             "fichiers suivis.", "Les allers-retours Windows/Linux se préparent dès le début."],
            ["Journaux de CI", "Les pages publiques des jobs masquent les journaux détaillés.",
             "Extraction des journaux réels via l'API GitHub et restitution en cadres "
             "terminal (figures 12, 14 et 16).",
             "Conserver les sorties d'exécution comme preuves reproductibles."],
        ],
        widths=[2.2, 4.4, 6.0, 4.4], font_size=7.1,
        align=["l", "l", "l", "l"], first_col_bold=True, keep_together=False)

    K.h2("7.3 Adéquation entre objectifs et résultats")
    K.par(
        "Les six objectifs fixés au paragraphe 1.3 peuvent être confrontés aux "
        "réalisations et à leurs preuves. Le tableau 16 montre que chacun est atteint, "
        "avec deux réserves explicitées ci-après.",
        space_after=3)
    K.table_caption("Adéquation entre objectifs, réalisations et preuves")
    K.make_table(
        ["Objectif (§1.3)", "Réalisation", "Preuve"],
        [
            ["Application support", "API REST FastAPI (7 endpoints), interface web, PostgreSQL 16",
             "Figure 9 (captures 01 et 09), 37 tests, `/health` et `/api/stats` en production"],
            ["Gestion du code source", "Dépôt public, 10 commits atomiques, Conventional Commits, README",
             "Figure 3, tableau 10, pages GitHub du dépôt"],
            ["Intégration continue", "5 jobs : lint, tests PostgreSQL + couverture, build + Trivy",
             "Tableau 11, figures 5, 7 et 8, rapports `coverage.xml` et `trivy-report`"],
            ["Conteneurisation et orchestration", "Image multi-étapes non-root (308 Mo), stacks dev et prod",
             "Extraits §3.4, figure 16 (conteneurs `healthy`), images GHCR"],
            ["Livraison et déploiement continus", "Publication GHCR par tag SHA, runner self-hosted, smoke test",
             "Figures 10 à 16, journal du job `deploy`, réponse `/health`"],
            ["Documentation et reproductibilité", "README, guide runner, rapport généré par script",
             "Dépôt public, dossier `rapport/`, présent document"],
        ],
        widths=[3.0, 6.0, 8.0], font_size=7.4, align=["l", "l", "l"],
        first_col_bold=True, keep_together=True)
    K.par(
        "Deux réserves nuancent ce tableau : le scan Trivy est volontairement non "
        "bloquant, et la reproductibilité complète du déploiement dépend du runner "
        "self-hosted, documenté mais non automatisé par un script d'installation. Ces "
        "deux points sont repris dans les perspectives.",
        space_after=4)

    K.h2("7.4 Perspectives d'évolution")
    K.par(
        "Plusieurs prolongements naturels permettraient de rapprocher encore cette chaîne "
        "d'une plateforme de production complète :", space_after=2)
    K.bullets([
        "**Environnement de staging et approbation** : ajouter un environnement de "
        "préproduction et une validation manuelle (GitHub Environments) avant la mise en "
        "production, puis un déploiement bleu-vert ou canari.",
        "**Sécurité plus stricte** : rendre le scan Trivy bloquant sur certains seuils, "
        "activer Dependabot et le *secret scanning*, générer un SBOM et signer les images "
        "(Cosign, attestations de provenance).",
        "**Gestion des schémas et des données** : introduire les migrations Alembic, "
        "planifier et tester les sauvegardes/restaurations du volume PostgreSQL.",
        "**Observabilité** : exposer des métriques Prometheus, centraliser les journaux "
        "(Loki) et construire des tableaux de bord Grafana ; automatiser le calcul des "
        "métriques DORA.",
        "**Orchestration multi-hôtes** : décliner les manifestes Helm ou Kustomize pour "
        "Kubernetes, avec un déploiement GitOps « pull » (Argo CD ou Flux) et une "
        "construction multi-architecture (amd64/arm64).",
        "**Qualité du code et des tests** : ajouter des tests d'interface, un *hook* "
        "pre-commit partageant la configuration Ruff, et des tests de charge sur l'API.",
    ], size=9.5)

    K.h2("7.5 Retour d'expérience et compétences mobilisées")
    K.par(
        "Ce projet individuel a mobilisé et consolidé plusieurs compétences du "
        "référentiel du module, au-delà de la simple connaissance des outils :",
        space_after=2)
    K.bullets([
        "**Ingénierie logicielle** : conception d'une API REST typée (FastAPI, Pydantic, "
        "SQLAlchemy 2), séparation des couches et tests d'intégration sans *mock*.",
        "**Maîtrise de Git** : commits atomiques, messages normés, réécriture contrôlée "
        "d'un commit (`--amend`, `--force-with-lease`) et lecture de l'historique pour "
        "vérifier la traçabilité.",
        "**Automatisation** : écriture d'un workflow déclaratif en cinq jobs, gestion des "
        "dépendances entre jobs (`needs`), des services conteneurisés, des caches et des "
        "artefacts.",
        "**Conteneurisation** : rédaction d'un `Dockerfile` multi-étapes, réduction de la "
        "surface d'attaque (image *slim*, utilisateur non-root, `HEALTHCHECK`) et "
        "orchestration déclarative avec Compose.",
        "**Culture DevSecOps** : moindre privilège des jetons, gestion des secrets hors "
        "du dépôt, analyse de vulnérabilités et interprétation d'un rapport Trivy.",
        "**Déploiement et exploitation** : installation d'un runner self-hosted, "
        "diagnostic des interactions avec Docker Desktop, smoke test et collecte de "
        "preuves reproductibles.",
    ], size=9.4)
    K.par(
        "Sur le plan méthodologique, la principale difficulté n'a pas été d'écrire les "
        "fichiers de configuration mais de faire converger des contraintes hétérogènes — "
        "ports occupés sur l'hôte, session Docker Desktop, encodage Windows/Linux, "
        "filtrage des déclenchements — vers un pipeline prévisible. Documenter chaque "
        "incident dans le tableau 15, puis automatiser sa prévention, a été le fil "
        "directeur de la démarche.",
        space_after=4)

    K.h2("7.6 Conclusion")
    K.par(
        "Ce projet a permis de construire et de valider une **chaîne DevOps complète** "
        "autour de TaskFlow, de la gestion de versions jusqu'au déploiement automatisé et "
        "vérifié. Les cinq jobs du pipeline — lint, tests sur PostgreSQL avec couverture, "
        "build et scan Trivy, publication GHCR, déploiement sur runner self-hosted — "
        "s'enchaînent en environ trois minutes, avec des résultats mesurés : **37 tests "
        "réussis**, **98,15 % de couverture**, **0 vulnérabilité critique ou haute** et un "
        "service déployé en bonne santé sur le port 8010.",
        space_after=5)
    K.par(
        "Au-delà des outils, le principal apport réside dans la **démarche** : chaque "
        "exigence de qualité a été traduite en une barrière automatique, chaque étape "
        "produit une preuve vérifiable (artefact, tag d'image, journal, capture), et "
        "chaque incident rencontré a été corrigé durablement puis documenté. La chaîne est "
        "reproductible : le dépôt public, le README, le guide du runner et le présent "
        "rapport — dont la génération est elle-même scriptée — permettent de rejouer "
        "l'ensemble sur une autre machine. Les perspectives esquissées (staging, sécurité "
        "renforcée, observabilité, Kubernetes) ouvrent la voie à une plateforme de "
        "livraison encore plus robuste, sans remettre en cause les choix open source "
        "retenus.",
        space_after=4)


# ====================================================================== BIBLIOGRAPHIE
def section_bibliography():
    K.h1("Bibliographie")
    refs = [
        "KIM, G., DEBOIS, P., WILLIS, J., HUMBLE, J. *The DevOps Handbook*, 2e éd., "
        "IT Revolution Press, 2021.",
        "FORGREN, N., HUMBLE, J., KIM, G. *Accelerate: The Science of Lean Software and "
        "DevOps*, IT Revolution Press, 2018.",
        "HÜTTERMANN, M. *DevOps for Developers*, Apress, 2012.",
        "WILLIS, J. « What Devops Means to Me », blog Chef, 2010. "
        "`https://www.chef.io/blog/what-devops-means-to-me`",
        "Git — Documentation officielle. `https://git-scm.com/doc`",
        "GitHub — GitHub Actions Documentation. `https://docs.github.com/actions`",
        "Astral — Ruff Documentation. `https://docs.astral.sh/ruff/`",
        "pytest — Documentation. `https://docs.pytest.org/`",
        "Docker — Documentation. `https://docs.docker.com/`",
        "Docker — Docker Compose Documentation. `https://docs.docker.com/compose/`",
        "Kubernetes — Documentation. `https://kubernetes.io/docs/`",
        "Aqua Security — Trivy Documentation. `https://trivy.dev/`",
        "GitHub — Working with the Container Registry (GHCR). "
        "`https://docs.github.com/packages/working-with-a-github-packages-registry/working-with-the-container-registry`",
        "FastAPI — Documentation. `https://fastapi.tiangolo.com/`",
        "PostgreSQL 16 — Documentation. `https://www.postgresql.org/docs/16/`",
        "SQLAlchemy 2.0 — Documentation. `https://docs.sqlalchemy.org/`",
        "GitHub — Self-hosted runners. "
        "`https://docs.github.com/actions/hosting-your-own-runners`",
        "DORA (DevOps Research and Assessment) — *Research Program*. `https://dora.dev/`",
        "FOWLER, M. « Continuous Integration », martinfowler.com, 2006. "
        "`https://martinfowler.com/articles/continuousIntegration.html`",
        "HUMBLE, J., FARLEY, D. *Continuous Delivery: Reliable Software Releases through "
        "Build, Test, and Deployment Automation*, Addison-Wesley, 2010.",
        "Conventional Commits — Spécification 1.0.0. `https://www.conventionalcommits.org/`",
        "Twelve-Factor App — Méthodologie. `https://12factor.net/`",
        "SLSA — *Supply-chain Levels for Software Artifacts*, OpenSSF / Linux Foundation. "
        "`https://slsa.dev/`",
        "NIST — *Secure Software Development Framework (SSDF) Version 1.1*, NIST SP 800-218, "
        "2022. `https://csrc.nist.gov/pubs/sp/800/218/final`",
        "GitHub — *Security hardening for GitHub Actions*. "
        "`https://docs.github.com/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions`",
    ]
    for i, ref in enumerate(refs, 1):
        p = K.doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = K._ALIGN["left"]
        pf.left_indent = K.Cm(0.85)
        pf.first_line_indent = K.Cm(-0.85)
        pf.space_before = 0
        pf.space_after = K.Pt(3.0)
        pf.line_spacing = 1.05
        r = p.add_run(f"[{i}]\u00a0\u00a0")
        r.font.name = K.BODY_FONT
        r.font.size = K.Pt(8.8)
        r.font.bold = True
        r.font.color.rgb = K.BLUE_DARK
        K._set_run_fonts(r, K.BODY_FONT)
        K.rich(p, ref, size=8.8, color=K.BODY)
    K.spacer(4)
    K.par(
        "Toutes les URL ont été consultées le 27 décembre 2026. Les sources primaires du "
        "projet restent le dépôt GitHub `https://github.com/moramous-prog/taskflow-devops`, "
        "le workflow `.github/workflows/ci-cd.yml` et les journaux du run #3.",
        size=8.2, color=K.MUTED, italic=True, align="left", space_before=4, space_after=0)


def build():
    section_ci_cd()
    section_screenshots()
    section_bilan()
    section_bibliography()
