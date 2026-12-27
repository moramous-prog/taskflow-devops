# -*- coding: utf-8 -*-
"""Sections 1 à 4 du rapport TaskFlow : introduction, concepts, architecture, commits."""
import subprocess

import docx_kit as K


def _git_commits():
    """Retourne l'historique local (hash court, sujet) dans l'ordre chronologique."""
    try:
        out = subprocess.check_output(
            ["git", "log", "--reverse", "--format=%h|%s"], cwd=K.ROOT, text=True,
            encoding="utf-8", errors="replace")
        rows = []
        for line in out.splitlines():
            if "|" in line:
                h, s = line.split("|", 1)
                rows.append((h.strip(), s.strip()))
        return rows
    except Exception:
        return []


# ====================================================================== 1. INTRODUCTION
def section_introduction():
    K.h1("1. Introduction")
    K.h2("1.1 Contexte")
    K.par(
        "Les organisations numériques sont soumises à une double exigence : livrer plus "
        "rapidement de nouvelles fonctionnalités et garantir un niveau élevé de qualité et de "
        "fiabilité. L'approche **DevOps** répond à cette tension en rapprochant les équipes de "
        "développement et d'exploitation, et en automatisant les étapes répétitives du cycle "
        "de vie logiciel. Elle s'appuie sur des pratiques désormais incontournables : gestion "
        "de versions, intégration continue, tests automatisés, conteneurisation, livraison et "
        "déploiement continus, infrastructure as code et surveillance de l'exécution [1], [2].",
        space_after=5)
    K.par(
        "Dans le cadre du module **Ingénierie DevOps** du Master IGov, ce projet individuel "
        "demande de choisir une application et de mettre en place une chaîne DevOps complète "
        "automatisant les différentes étapes de son cycle de vie, du développement jusqu'au "
        "déploiement, en privilégiant les solutions open source. L'application retenue est "
        "**TaskFlow**, un gestionnaire de tâches développé pour l'occasion. Elle sert de "
        "support concret à une chaîne allant du `git push` jusqu'à l'application déployée et "
        "vérifiée sur la machine cible.",
        space_after=5)

    K.h2("1.2 Problématique")
    K.par(
        "La problématique centrale de ce travail peut être formulée ainsi : **comment "
        "concevoir, automatiser et documenter une chaîne DevOps complète, fiable et "
        "reproductible pour une application web, depuis la validation du code jusqu'à son "
        "déploiement, en s'appuyant sur des outils open source ?** Cette question se décline "
        "en plusieurs sous-questions :")
    K.bullets([
        "**Traçabilité** : comment organiser le code source et son historique pour que chaque "
        "évolution soit identifiable, réversible et compréhensible ?",
        "**Qualité** : comment vérifier automatiquement le style, le formatage et le "
        "comportement de l'application à chaque modification, y compris face à une vraie base "
        "PostgreSQL ?",
        "**Reproductibilité** : comment empaqueter l'application et ses dépendances dans un "
        "artefact immuable, testable et déployable sur n'importe quelle machine équipée de "
        "Docker ?",
        "**Sécurité** : comment intégrer l'analyse de vulnérabilités, la réduction des "
        "privilèges et la gestion des secrets sans ralentir le cycle de livraison ?",
        "**Automatisation de la livraison** : comment publier l'image construite et la "
        "déployer automatiquement sur la machine cible, puis vérifier que le service est "
        "réellement opérationnel ?",
    ])
    K.spacer(2)

    K.h2("1.3 Objectifs du projet")
    K.par(
        "Pour répondre à cette problématique, six objectifs complémentaires ont été fixés. "
        "Chacun est associé à un résultat vérifiable, exploité dans la partie pratique du "
        "rapport :", space_after=3)
    K.numbered([
        "**Application support** : développer TaskFlow, une API REST FastAPI documentée et "
        "une interface web statique, stockant les tâches dans PostgreSQL.",
        "**Gestion du code source** : héberger le projet sur GitHub avec un historique de "
        "commits atomiques, des messages normalisés et un dépôt public.",
        "**Intégration continue** : exécuter à chaque push et à chaque pull request le lint, "
        "le formatage, les tests automatisés avec seuil de couverture, le build de l'image "
        "Docker et le scan de sécurité.",
        "**Conteneurisation et orchestration locale** : produire une image multi-étapes "
        "minimale, non-root et auto-vérifiée, puis décrire la stack `app` + `db` avec Docker "
        "Compose dans des déclinaisons développement et production.",
        "**Livraison et déploiement continus** : publier l'image sur GitHub Container Registry "
        "avec un tag immuable `sha-<commit>`, puis la déployer automatiquement via un runner "
        "self-hosted et vérifier la santé de l'application par un smoke test.",
        "**Documentation et reproductibilité** : rédiger un README complet, un guide "
        "d'installation du runner et le présent rapport, dont la génération est elle-même "
        "automatisée à partir des données réelles du projet.",
    ])

    K.h2("1.4 Périmètre et choix directeurs")
    K.par(
        "Le périmètre est celui d'une **application unique dans un dépôt unique**, avec une "
        "cible de déploiement locale : la machine de développement Windows équipée de Docker "
        "Desktop, ce qui évite toute dépendance à un cloud payant tout en reproduisant les "
        "mécanismes d'une mise en production réelle (image immuable, registre, runner, smoke "
        "test). Cinq principes ont guidé les choix techniques : **open source d'abord** ; "
        "**simplicité de mise en œuvre** pour rester maîtrisable dans le temps imparti ; "
        "**sécurité par défaut** (moindre privilège, non-root, scan d'image) ; **reproductibilité** "
        "(versions figées, configuration par variables d'environnement, infrastructure décrite "
        "sous forme de code) ; et **observabilité minimale** via une sonde de santé et des "
        "journaux vérifiables. L'orchestration multi-hôtes avec Kubernetes est volontairement "
        "écartée au profit de Docker Compose, plus adapté à une cible mono-machine ; elle est "
        "citée comme perspective d'évolution.", space_after=5)

    K.h2("1.5 Démarche méthodologique et étapes de réalisation")
    K.par(
        "La réalisation a suivi une démarche incrémentale en cinq étapes, chacune "
        "conclue par un commit sur la branche `main`. L'application a d'abord été "
        "développée et testée localement, puis conteneurisée, avant que la chaîne "
        "d'automatisation ne soit ajoutée couche par couche : lint et tests d'abord, "
        "build et scan ensuite, publication et déploiement enfin. Ce séquencement "
        "présente un double avantage : chaque brique est vérifiable isolément, et "
        "l'échec d'une étape ne masque pas les problèmes des suivantes. Le tableau 1 "
        "récapitule les activités menées et les preuves associées.",
        space_after=3)
    K.table_caption("Étapes de réalisation, activités et preuves")
    K.make_table(
        ["Étape", "Activités principales", "Preuve / résultat"],
        [
            ["1. Cadrage et outillage",
             "Choix de l'application et de la pile open source ; initialisation du dépôt, "
             "de `pyproject.toml`, de `.gitignore` et de `.env.example`.",
             "Commit `f51a230` ; configuration Ruff et pytest opérationnelle."],
            ["2. Développement de l'application",
             "API REST FastAPI (modèles, schémas, routeur), interface web statique, puis "
             "les 37 tests pytest couvrant les endpoints et la validation.",
             "Commits `28b4544`, `5209f32`, `e7294a0` ; 37 tests réussis en local (99,07 %)."],
            ["3. Conteneurisation et orchestration",
             "`Dockerfile` multi-étapes non-root avec healthcheck ; stacks Compose de "
             "développement (`taskflow-dev`) et de production (`taskflow-prod`).",
             "Commit `e28dfaf` ; build de l'image et `/health` vérifiés dans le conteneur."],
            ["4. Intégration et déploiement continus",
             "Workflow GitHub Actions en cinq jobs ; runner self-hosted Windows ; "
             "publication GHCR par tag SHA ; smoke test et guides d'exploitation.",
             "Commits `3f88dc5`, `d04a096`, `09e16d2` ; run #3 vert (5/5 jobs) sur le commit `09e16d2`."],
            ["5. Documentation et rapport",
             "Rédaction du README, des captures commentées et du présent rapport généré "
             "par script à partir des données et journaux réels.",
             "Commits `c2bf2ca` et du rapport ; dépôt public complet et reproductible."],
        ],
        widths=[2.9, 7.3, 6.8], font_size=7.5, align=["l", "l", "l"],
        first_col_bold=True, keep_together=True)
    K.par(
        "Cette progression se reflète directement dans l'historique Git (section 4) : "
        "chaque étape correspond à un ou plusieurs commits dont le message décrit le "
        "livrable produit, ce qui rend la construction du projet vérifiable a "
        "posteriori.",
        space_after=4)

    K.h2("1.6 Organisation du rapport")
    K.par(
        "Le rapport suit la structure demandée dans l'énoncé. La section 2 présente les "
        "définitions et concepts fondamentaux du DevOps. La section 3 décrit l'architecture "
        "technique et les outils. La section 4 retrace l'historique des commits Git. La "
        "section 5 détaille la mise en œuvre de la chaîne CI/CD. La section 6 illustre le "
        "fonctionnement par des captures d'écran commentées. La section 7 dresse le bilan des "
        "résultats, expose les difficultés rencontrées et leurs solutions, puis conclut et "
        "trace des perspectives. La bibliographie clôt le document.",
        space_after=4)


# ====================================================================== 2. CONCEPTS
def section_concepts():
    K.h1("2. Définitions et concepts fondamentaux du DevOps")

    K.h2("2.1 Origine et définition du DevOps")
    K.par(
        "Le terme **DevOps** apparaît à la fin des années 2000, dans le prolongement des "
        "méthodes agiles, du Lean et des bonnes pratiques ITIL. Popularisé à partir de 2009 "
        "autour de Patrick Debois, il désigne à la fois une **culture**, un **ensemble de "
        "pratiques** et une **boîte à outils** visant à supprimer les silos entre les équipes "
        "de développement (*Dev*) et les équipes d'exploitation (*Ops*). L'objectif est de "
        "livrer des changements plus fréquents, plus fiables et plus rapidement, tout en "
        "réduisant les risques associés à chaque mise en production [1], [3].",
        space_after=5)
    K.par(
        "Le DevOps ne se réduit pas à l'automatisation : il repose aussi sur la "
        "responsabilisation partagée (« *you build it, you run it* »), sur la mesure des "
        "résultats et sur l'amélioration continue. La figure 1 rappelle les huit activités "
        "du cycle de vie logiciel et la boucle de rétroaction qui les relie.",
        space_after=3)
    K.figure("fig_devops_loop.png", 17.0,
             "Le cycle de vie DevOps : huit activités en boucle fermée et rétroaction continue.")
    K.par(
        "Dans ce projet, les phases *Plan* et *Code* sont couvertes par Git et GitHub, les "
        "phases *Build* et *Test* par GitHub Actions, *Release* par la publication sur GHCR, "
        "*Deploy* par le runner self-hosted et Docker Compose, et les phases *Operate* et "
        "*Monitor* par le `HEALTHCHECK`, le smoke test et les journaux d'exécution.",
        space_after=4)

    K.h2("2.2 Principes fondamentaux et cadre CALMS")
    K.par(
        "L'approche DevOps s'organise autour de trois principes souvent appelés les "
        "**trois voies** [1] : (1) le **flux** (*flow*), qui vise à accélérer le passage du "
        "code du développement à la production en réduisant les lots et les attentes ; "
        "(2) la **rétroaction** (*feedback*), qui fait remonter les défauts le plus tôt "
        "possible grâce aux tests, aux analyses et à la supervision ; (3) l'**apprentissage "
        "continu**, qui transforme chaque incident en amélioration durable. Le cadre "
        "**CALMS** [4] résume les dimensions humaines et techniques de cette culture "
        "(tableau 2).",
        space_after=3)
    K.table_caption("Le cadre CALMS et sa traduction dans TaskFlow")
    K.make_table(
        ["Dimension", "Principe", "Mise en œuvre dans le projet"],
        [
            ["**Culture**", "Responsabilité partagée entre développement et exploitation, "
             "collaboration et transparence.", "Une seule branche `main`, des commits lisibles, "
             "un README et un guide de déploiement qui documentent le fonctionnement."],
            ["**Automation**", "Automatiser les tâches répétitives et supprimer les erreurs "
             "manuelles.", "Pipeline GitHub Actions en 5 jobs ; build, test, publication et "
             "déploiement entièrement automatisés."],
            ["**Lean**", "Limiter le travail en cours, réduire les lots et les gaspillages.",
             "Commits atomiques, un seul dépôt, un seul environnement cible, `concurrency` "
             "qui annule les exécutions obsolètes."],
            ["**Measurement**", "Mesurer la qualité et la performance du flux pour décider.",
             "37 tests, couverture de 98,15 %, durée du pipeline, nombre de vulnérabilités, "
             "santé des conteneurs."],
            ["**Sharing**", "Partager les connaissances, les outils et les retours "
             "d'expérience.", "Dépôt public, documentation du runner, rapport reproductible "
             "et historique Git explicite."],
        ],
        widths=[2.3, 6.2, 8.5], font_size=7.9, align=["l", "l", "l"], first_col_bold=False,
        keep_together=True)

    K.h2("2.3 Intégration continue, livraison continue et déploiement continu")
    K.par(
        "L'**intégration continue (CI)** consiste à fusionner fréquemment les évolutions dans "
        "une branche partagée et à vérifier automatiquement chaque intégration par une "
        "construction et des tests [19]. Elle déplace la détection des défauts vers la gauche "
        "du cycle (*shift left*) : un défaut détecté en quelques minutes coûte beaucoup moins "
        "cher qu'un incident découvert en production. La **livraison continue** (*Continuous "
        "Delivery*) va plus loin : chaque modification validée produit un artefact prêt à "
        "être déployé, le passage en production pouvant rester déclenché par une décision "
        "humaine. Le **déploiement continu** (*Continuous Deployment*) supprime cette "
        "validation manuelle : tout changement ayant franchi les barrières de qualité est "
        "déployé automatiquement [20].",
        space_after=5)
    K.par(
        "Le projet implémente un véritable **déploiement continu sur la branche `main`** : un "
        "push sur `main` déclenche le lint, les tests, le build, le scan, la publication puis "
        "le déploiement, tandis qu'une *pull request* s'arrête après le job de build et de "
        "scan. Les **barrières de qualité** (*quality gates*) sont le lint et le formatage "
        "obligatoires, les 37 tests avec un seuil minimal de couverture de 85 %, la "
        "construction d'une image non-root et l'analyse Trivy des vulnérabilités "
        "`CRITICAL` et `HIGH`.",
        space_after=4)
    K.par(
        "Les trois pratiques se distinguent par le degré d'automatisation de la mise en "
        "production. En **intégration continue**, seules la fusion et la vérification sont "
        "automatisées. En **livraison continue**, chaque modification validée donne un "
        "artefact déployable, mais la décision de mise en production reste humaine. En "
        "**déploiement continu**, cette décision est elle-même automatisée. TaskFlow "
        "illustre les trois niveaux selon l'événement : une *pull request* déclenche "
        "l'intégration continue (lint, tests, build et scan) sans publier ni déployer ; "
        "un push sur `main` va jusqu'au déploiement continu, la seule « approbation » "
        "étant le passage réussi de toutes les barrières.",
        space_after=4)

    K.h2("2.4 Conteneurisation et orchestration")
    K.par(
        "Une **machine virtuelle** embarque un système d'exploitation complet et un noyau "
        "invité, tandis qu'un **conteneur** partage le noyau de la machine hôte et isole "
        "seulement les processus, le système de fichiers et le réseau. Cette différence rend "
        "les conteneurs plus légers et plus rapides à démarrer. Une **image Docker** est un "
        "artefact immuable, construit à partir d'un `Dockerfile`, stocké dans un **registre** "
        "(Docker Hub, GHCR, etc.) et instancié en conteneurs [9]. L'immutabilité garantit que "
        "l'image testée en intégration continue est exactement celle qui sera déployée.",
        space_after=5)
    K.par(
        "L'**orchestration** consiste à décrire et piloter plusieurs conteneurs : réseaux, "
        "volumes, ordre de démarrage, sondes de santé et redémarrage. **Docker Compose** "
        "couvre ce besoin sur une machine unique à partir d'un fichier YAML déclaratif [10], "
        "tandis que **Kubernetes** cible des clusters multi-hôtes avec réplication, "
        "répartition de charge et auto-réparation [11]. Le projet utilise Docker Compose pour "
        "l'orchestration locale en développement et en production, et réserve Kubernetes aux "
        "perspectives d'évolution. Le `Dockerfile` de TaskFlow applique les bonnes pratiques "
        "de construction : **build multi-étapes** (un étage *builder* pour l'environnement "
        "virtuel, un étage *runtime* minimal), image `python:3.12-slim`, **utilisateur "
        "non-root**, `HEALTHCHECK` intégré et `CMD` explicite.",
        space_after=4)

    K.h2("2.5 Infrastructure as Code et GitOps")
    K.par(
        "L'**Infrastructure as Code (IaC)** consiste à décrire l'infrastructure et la "
        "configuration dans des fichiers versionnés, relus et appliqués automatiquement, au "
        "lieu d'effectuer des changements manuels. Dans ce projet, le `Dockerfile`, les deux "
        "fichiers Compose et le workflow GitHub Actions constituent le code d'infrastructure : "
        "ils sont versionnés avec l'application et suffisent à reconstruire tout "
        "l'environnement. Le **GitOps** pousse la logique plus loin en faisant de Git la "
        "source de vérité unique : une modification validée dans Git est automatiquement "
        "réconciliée vers l'environnement cible. Le déploiement mis en œuvre ici est un "
        "GitOps de type *push* : le pipeline réagit à un push sur `main`, publie l'image puis "
        "applique le nouvel état sur le runner. Une approche *pull* avec un agent de "
        "réconciliation (Argo CD, Flux) constituerait une évolution naturelle.",
        space_after=4)

    K.h2("2.6 Observabilité, métriques DORA et DevSecOps")
    K.par(
        "L'**observabilité** regroupe les moyens de comprendre l'état interne d'un système à "
        "partir de signaux externes : journaux, métriques, traces et sondes de santé. Un "
        "déploiement n'est réussi que si l'on peut le vérifier ; c'est le rôle du "
        "`HEALTHCHECK` Docker, de l'endpoint `/health` (qui teste aussi la base) et du smoke "
        "test exécuté en fin de pipeline. Les **métriques DORA** [2], [18] mesurent la "
        "performance du flux : fréquence de déploiement, délai entre le commit et la mise en "
        "production (*lead time for changes*), taux d'échec des changements et temps de "
        "restauration du service (*MTTR*).",
        space_after=5)
    K.par(
        "Le **DevSecOps** intègre la sécurité tout au long de la chaîne plutôt qu'en fin de "
        "projet : analyse de l'image par Trivy, image minimale sans outils de compilation, "
        "utilisateur non-root, permissions du jeton de workflow réduites au strict nécessaire "
        "(`contents: read`, `packages: write` uniquement pour la publication), aucun secret "
        "dans le dépôt et génération d'un fichier d'environnement éphémère sur le runner. Le "
        "tableau 3 relie chaque concept à sa traduction concrète dans TaskFlow.",
        space_after=3)
    K.table_caption("Concepts DevOps et application concrète dans le projet")
    K.make_table(
        ["Concept", "Outil ou mécanisme", "Application dans TaskFlow"],
        [
            ["Intégration continue", "GitHub Actions, Ruff, pytest, PostgreSQL 16",
             "5 jobs enchaînés ; 37 tests et couverture 98,15 % sur un vrai service PostgreSQL."],
            ["Livraison / déploiement continus", "GHCR, runner self-hosted, Docker Compose",
             "Publication de l'image au format `sha-<commit>` puis `docker compose up -d` et "
             "smoke test `/health`."],
            ["Infrastructure as Code", "Dockerfile, Compose, workflow YAML",
             "Toute la plateforme est décrite dans des fichiers versionnés dans Git."],
            ["Conteneurisation", "Docker, build multi-étapes",
             "Image `python:3.12-slim`, utilisateur `app` non-root, `HEALTHCHECK` sur `/health`."],
            ["Orchestration", "Docker Compose",
             "Stacks `taskflow-dev` et `taskflow-prod` : services `app` et `db`, volume, réseau, "
             "démarrage conditionné à la santé de `db`."],
            ["DevSecOps", "Trivy, jeton éphémère, moindre privilège",
             "Scan `CRITICAL/HIGH` (0 vulnérabilité sur 26 cibles), aucun secret commité, "
             "permissions limitées par job."],
            ["Observabilité et mesure", "`/health`, healthchecks, smoke test, journaux",
             "Déploiement validé automatiquement ; durée, couverture et vulnérabilités "
             "suivies à chaque exécution."],
        ],
        widths=[2.9, 5.0, 9.1], font_size=7.7, align=["l", "l", "l"], keep_together=True)

    K.h2("2.7 Sécurité de la chaîne d'approvisionnement logicielle")
    K.par(
        "Une chaîne DevOps automatisée élargit la surface d'attaque : chaque composant "
        "tiers (actions GitHub, images de base, bibliothèques Python) et chaque secret "
        "manipulé par le pipeline devient un maillon critique. Les référentiels **SLSA** "
        "(*Supply-chain Levels for Software Artifacts*) [23] et le **NIST Secure Software "
        "Development Framework** [24] recommandent de protéger le code source, de tracer "
        "les dépendances, de sécuriser la construction et de produire des preuves "
        "vérifiables à chaque étape. Le **DevSecOps** traduit ces exigences en contrôles "
        "intégrés au pipeline plutôt qu'en audits ponctuels : moindre privilège des "
        "jetons, analyse continue des images, séparation des environnements et "
        "validation systématique des artefacts avant déploiement.",
        space_after=5)
    K.par(
        "Le tableau 4 confronte les menaces les plus courantes d'une chaîne CI/CD aux "
        "contre-mesures effectivement mises en place dans TaskFlow, et signale les "
        "limites assumées qui font l'objet des perspectives de la section 7.4.",
        space_after=3)
    K.table_caption("Menaces ciblant une chaîne CI/CD et contre-mesures appliquées")
    K.make_table(
        ["Menace", "Effet redouté", "Contre-mesure dans TaskFlow", "Limite résiduelle"],
        [
            ["Code non conforme ou régression", "Défaut livré en production",
             "Lint et tests bloquants avant tout build ; 37 tests sur PostgreSQL 16 ; "
             "seuil de couverture de 85 %.",
             "Pas de tests d'interface ni de charge."],
            ["Dépendance ou image vulnérable", "Exploitation d'une faille connue",
             "Image `python:3.12-slim` minimale ; scan Trivy `CRITICAL/HIGH` à chaque "
             "build, rapport archivé.",
             "Scan non bloquant (`exit-code: 0`), pas de SBOM."],
            ["Fuite de secret", "Accès non autorisé au registre ou à la base",
             "Aucun secret dans Git ; `GITHUB_TOKEN` éphémère ; `.env.deploy` généré sur "
             "le runner et ignoré par Git ; `.dockerignore`.",
             "Valeur de repli de développement pour `POSTGRES_PASSWORD`."],
            ["Compromission d'une action tierce", "Exécution de code arbitraire dans le workflow",
             "Actions officielles limitées aux besoins du job ; permissions réduites à "
             "`contents: read` (`packages: write` pour `publish` seulement).",
             "Actions épinglées par version majeure et non par empreinte SHA."],
            ["Image falsifiée ou déployée à tort", "Exécution d'un artefact non validé",
             "Chaîne linéaire `needs` ; publication uniquement sur `main` ; tag immuable "
             "`sha-<commit>` consommé par le déploiement.",
             "Image non signée (Cosign), aucune attestation de provenance."],
            ["Déploiement sur un environnement altéré", "Service indisponible ou incohérent",
             "Runner dédié avec label `taskflow-deploy` ; Compose déclaratif ; smoke test "
             "bloquant et journaux collectés.",
             "Machine unique, sans supervision continue ni alerte."],
        ],
        widths=[2.6, 2.7, 6.6, 5.1], font_size=7.1, align=["l", "l", "l", "l"],
        first_col_bold=True, keep_together=False)

    K.h2("2.8 Lecture critique : apports et limites de l'approche DevOps")
    K.par(
        "Le DevOps n'est pas une solution magique : l'automatisation accélère le flux "
        "mais amplifie aussi les erreurs lorsqu'une barrière est mal calibrée. Trois "
        "limites reviennent dans la littérature [1], [2], [20]. D'abord, la "
        "**complexité outillage** : multiplier les composants (CI, registre, scan, "
        "orchestration) crée une dette de maintenance et de compétences, et un pipeline "
        "trop lourd devient parfois plus difficile à faire évoluer que l'application "
        "elle-même. Ensuite, le **risque de métriques décoratives** : un taux de "
        "couverture élevé ou un pipeline vert ne garantissent pas l'absence de défauts "
        "fonctionnels, si bien que les indicateurs peuvent être optimisés pour eux-mêmes "
        "plutôt que pour la valeur livrée. Enfin, la **dépendance à l'environnement** : "
        "un runner self-hosted, une image de base ou un service tiers constituent des "
        "points de défaillance uniques que seule la redondance permet de réduire.",
        space_after=5)
    K.par(
        "Ces limites guident plusieurs choix du projet : le pipeline reste volontairement "
        "linéaire et lisible (cinq jobs, un seul fichier YAML), les métriques sont "
        "rapportées à des preuves concrètes (rapport de couverture, rapport Trivy, tag "
        "d'image, réponse du smoke test) et les composants critiques sont documentés "
        "dans le README et le guide du runner. Les limites restantes — absence de "
        "redondance, scan non bloquant, pas de signature d'image — sont explicitées au "
        "tableau 4 et reprises comme axes d'amélioration.",
        space_after=4)


# ====================================================================== 3. ARCHITECTURE
def section_architecture():
    K.h1("3. Architecture technique et outils utilisés")

    K.h2("3.1 Vue d'ensemble de l'architecture")
    K.par(
        "L'architecture relie trois espaces : le **développeur** et le dépôt GitHub dans le "
        "cloud, le **registre d'images** GHCR, et la **machine de déploiement** Windows qui "
        "exécute le runner self-hosted et les conteneurs applicatifs. La figure 2 présente "
        "le flux de bout en bout.",
        space_after=3)
    K.figure("fig_architecture.png", 17.0,
             "Architecture de la chaîne DevOps TaskFlow : du dépôt GitHub au conteneur déployé.")
    K.par(
        "Le fonctionnement peut se résumer en cinq étapes : (1) le développeur pousse un "
        "commit sur la branche `main` ; (2) GitHub Actions exécute les jobs de lint, de "
        "tests, de build et de scan, puis de publication ; (3) l'image est poussée sur GHCR "
        "avec le tag `sha-<commit>` et le tag `latest` ; (4) le runner self-hosted, étiqueté "
        "`taskflow-deploy`, se connecte à GHCR, tire l'image et recrée la stack "
        "`docker-compose.prod.yml` ; (5) l'utilisateur accède à l'application sur le port "
        "8010, tandis que le pipeline vérifie `/health` avant de déclarer le déploiement "
        "réussi.",
        space_after=4)

    K.h2("3.2 Application support TaskFlow")
    K.par(
        "TaskFlow est volontairement simple mais réaliste. Le **backend** repose sur "
        "FastAPI 0.168.5, SQLAlchemy 2.1.10, Pydantic 2.14.4 et Uvicorn 0.58.0. La base de "
        "données est **PostgreSQL 16** dans les environnements conteneurisés et en CI ; en "
        "développement local sans Docker, une base SQLite fichier est utilisée par défaut. "
        "Le modèle `Task` comporte un identifiant, un titre, une description, un statut "
        "(`todo` / `done`), une priorité (`low` / `medium` / `high`), une date d'échéance "
        "optionnelle et des horodatages de création et de mise à jour. Les tables sont "
        "créées au démarrage par `Base.metadata.create_all`.",
        space_after=5)
    K.par(
        "Le tableau 5 décrit les colonnes de la table `tasks`. Les colonnes `status` et "
        "`priority` sont indexées pour accélérer les filtres de l'API, et les horodatages "
        "sont renseignés par la base (`server_default=func.now()`), ce qui limite les "
        "divergences de comportement entre SQLite et PostgreSQL.",
        space_after=3)
    K.table_caption("Modèle de données de la table tasks")
    K.make_table(
        ["Colonne", "Type", "Contraintes / défaut", "Rôle"],
        [
            ["`id`", "Entier", "Clé primaire, auto-incrémentée", "Identifiant technique de la tâche"],
            ["`title`", "Chaîne (200)", "Non nul, longueur 1 à 200, espaces normalisés",
             "Intitulé affiché et recherché"],
            ["`description`", "Texte", "Nullable ; chaîne vide convertie en `NULL`",
             "Détail optionnel, inclus dans la recherche"],
            ["`status`", "Chaîne (20)", "Non nul, indexé ; `todo` par défaut (`todo` / `done`)",
             "Progression de la tâche"],
            ["`priority`", "Chaîne (20)",
             "Non nul, indexé ; `medium` par défaut (`low` / `medium` / `high`)",
             "Priorisation et filtres"],
            ["`due_date`", "Date", "Nullable (`AAAA-MM-JJ`)", "Échéance optionnelle"],
            ["`created_at`", "Horodatage TZ", "Non nul, `server_default=func.now()`",
             "Date de création, tri par défaut"],
            ["`updated_at`", "Horodatage TZ", "Non nul, mis à jour par `onupdate=func.now()`",
             "Dernière modification"],
        ],
        widths=[2.1, 2.3, 6.6, 6.0], font_size=7.4, align=["l", "l", "l", "l"],
        keep_together=True)
    K.par(
        "L'**interface web** est servie directement par FastAPI à partir du dossier "
        "`app/static` : HTML, CSS et JavaScript natifs, sans étape de build front-end. Elle "
        "permet de créer, modifier, terminer, rouvrir et supprimer des tâches, de filtrer par "
        "statut et par priorité, de rechercher dans les titres et descriptions et d'afficher "
        "les statistiques de progression. La documentation OpenAPI est générée "
        "automatiquement par FastAPI, ce qui évite toute dérive entre le code et la "
        "documentation de l'API.",
        space_after=3)
    K.table_caption("Endpoints REST exposés par TaskFlow")
    K.make_table(
        ["Méthode", "Chemin", "Rôle", "Codes"],
        [
            ["GET", "/health", "Vérifie l'application et la base (`SELECT 1`)", "200"],
            ["GET", "/api/tasks", "Liste les tâches ; filtres `status`, `priority`, `search`",
             "200, 422"],
            ["POST", "/api/tasks", "Crée une tâche (statut initial `todo`)", "201, 422"],
            ["GET", "/api/tasks/{id}", "Retourne une tâche par identifiant", "200, 404"],
            ["PATCH", "/api/tasks/{id}", "Mise à jour partielle (titre, statut, priorité…)",
             "200, 404, 422"],
            ["DELETE", "/api/tasks/{id}", "Supprime une tâche", "204, 404"],
            ["GET", "/api/stats", "Statistiques globales (`total`, `todo`, `done`, taux)", "200"],
        ],
        widths=[1.7, 3.6, 8.5, 3.2], font_size=7.9, align=["c", "l", "l", "c"],
        keep_together=True)
    K.par(
        "Le tableau 6 recense les sept endpoints exposés (hors interface et "
        "documentation). La documentation interactive est disponible sur `/docs` "
        "(Swagger UI) et `/redoc` ; l'interface web est servie sur `/`. Le port conteneur "
        "est `8000`, publié sur le port hôte `8010` afin d'éviter les ports déjà "
        "occupés sur la machine de développement.",
        space_after=4)

    K.h2("3.3 Outils et versions")
    K.par(
        "Le tableau 7 récapitule les outils retenus, leurs versions et la justification de "
        "chaque choix. Les rôles et les bonnes pratiques associées s'appuient sur la "
        "documentation officielle de chaque outil [5]–[17]. Toutes les versions Python sont "
        "figées dans `requirements.txt` et `requirements-dev.txt` pour garantir la "
        "reproductibilité des builds.",
        space_after=3)
    K.table_caption("Outils, versions et justification des choix techniques")
    K.make_table(
        ["Outil", "Version", "Rôle dans la chaîne", "Justification"],
        [
            ["Git + GitHub", "2.56.1", "Versionnement, historique, dépôt public",
             "Standard décentralisé, gratuit, interface web et intégration CI/CD native."],
            ["GitHub Actions", "runners `ubuntu-latest`", "Orchestration du pipeline CI/CD",
             "Workflow déclaratif YAML, gratuit sur dépôt public, écosystème d'actions riche."],
            ["Ruff", "0.17.8", "Lint et formatage Python",
             "Très rapide, remplace Flake8/Black/isort, configuration unique dans `pyproject.toml`."],
            ["pytest + pytest-cov", "9.2.0 / 7.1.0", "Tests automatisés et couverture",
             "Standard de fait en Python, plugins matures, seuil d'échec configurable."],
            ["PostgreSQL", "16-alpine", "Base de données relationnelle",
             "Robuste, open source, image officielle légère, service conteneurisé en CI."],
            ["Docker + Buildx", "29.10.2", "Build et exécution de l'image",
             "Standard des conteneurs, builds multi-étapes et cache GHA."],
            ["Docker Compose", "5.8.1", "Orchestration locale `app` + `db`",
             "Déclaratif, natif avec Docker Desktop, adapté à une cible mono-machine."],
            ["Trivy", "0.70.0", "Scan de vulnérabilités de l'image",
             "Open source, rapide, sortie tableau lisible et rapport exploitable en CI."],
            ["GHCR", "—", "Registre d'images OCI",
             "Intégré à GitHub, authentification par `GITHUB_TOKEN`, paquets publics."],
            ["Runner self-hosted", "2.339.1", "Exécution du job de déploiement",
             "Accès direct à Docker Desktop, labels personnalisés, aucune ouverture réseau entrante."],
            ["FastAPI / SQLAlchemy / Uvicorn", "0.168.5 / 2.1.10 / 0.58.0",
             "Application et API REST", "Typage, validation Pydantic, documentation OpenAPI automatique."],
        ],
        widths=[2.9, 2.2, 4.3, 7.6], font_size=7.4, align=["l", "l", "l", "l"],
        keep_together=False)
    K.par(
        "Plusieurs alternatives ont été examinées avant de retenir cette pile. Le "
        "tableau 8 synthétise la comparaison : dans chaque cas, le critère décisif a été "
        "le couple « valeur pédagogique / coût d'exploitation » sur une machine unique, "
        "avec une préférence marquée pour les solutions open source et gratuites.",
        space_after=3)
    K.table_caption("Alternatives évaluées et raisons du choix retenu")
    K.make_table(
        ["Besoin", "Alternative écartée", "Avantage attendu", "Raison du choix de TaskFlow"],
        [
            ["Orchestration CI/CD", "Jenkins auto-hébergé", "Contrôle total, très répandu en entreprise",
             "Maintenance d'un serveur et de plugins jugée disproportionnée ; GitHub Actions "
             "est natif du dépôt et gratuit sur dépôt public."],
            ["Forge Git et CI", "GitLab.com (CI intégrée)", "Pipeline et registre dans la même forge",
             "GitHub offre le même niveau de service avec GHCR et un écosystème d'actions très "
             "documenté."],
            ["Moteur de conteneurs", "Podman / Buildah", "Démon absent, mode rootless",
             "Docker Desktop était déjà installé sur la cible ; Buildx et Docker Compose "
             "couvrent le besoin sans adaptation."],
            ["Registre d'images", "Docker Hub", "Notoriété et simplicité",
             "GHCR est intégré à GitHub : authentification par `GITHUB_TOKEN`, aucun compte "
             "ni jeton supplémentaire."],
            ["Orchestration multi-hôtes", "Kubernetes (k3s, kind)", "Réplication, auto-réparation, montée en charge",
             "Surdimensionné pour une application et une machine uniques ; retenu comme "
             "perspective (section 7.4)."],
            ["Analyse de vulnérabilités", "Grype / Snyk", "Scans complémentaires, bases variées",
             "Trivy couvre à la fois l'image, la base système et les paquets Python dans une "
             "seule action CI."],
        ],
        widths=[2.6, 2.9, 4.1, 7.4], font_size=7.2, align=["l", "l", "l", "l"],
        first_col_bold=True, keep_together=False)

    K.h2("3.4 Choix de conception et sécurité")
    K.bullets([
        "**Image minimale et non-root** : le `Dockerfile` construit l'environnement virtuel "
        "dans un étage *builder*, puis ne copie que `/opt/venv` et le code applicatif dans "
        "l'image finale `python:3.12-slim`. Un utilisateur système `app` est créé et activé "
        "par `USER app` ; les outils de développement et de test ne sont pas embarqués.",
        "**Sonde de santé applicative** : le `HEALTHCHECK` Docker interroge `/health` toutes "
        "les 15 secondes ; l'endpoint exécute un `SELECT 1` sur la base, ce qui vérifie à la "
        "fois l'application et la connectivité PostgreSQL.",
        "**Gestion des secrets** : aucun secret n'est commité. `.env.example` documente les "
        "variables attendues ; le workflow utilise le `GITHUB_TOKEN` éphémère fourni par "
        "GitHub, avec `packages: write` uniquement pour le job de publication. Le mot de passe "
        "PostgreSQL provient du secret `POSTGRES_PASSWORD` (avec une valeur de développement "
        "de repli), et `.env.deploy` est généré sur le runner puis ignoré par Git.",
        "**Défense en profondeur** : Trivy analyse l'image sur les vulnérabilités `CRITICAL` "
        "et `HIGH` en ignorant celles qui ne sont pas corrigées (`ignore-unfixed`), et le "
        "rapport est publié comme artefact. Les permissions par défaut du workflow sont "
        "réduites à `contents: read`.",
        "**Sobriété des déclenchements** : `concurrency` annule les exécutions obsolètes sur "
        "une même référence, et `paths-ignore` évite de relancer le pipeline (et donc un "
        "déploiement) pour les changements limités à `docs/`, `rapport/`, `livrables/` ou aux "
        "fichiers Markdown.",
        "**Alignement avec les Twelve-Factor Apps** : la configuration est portée par des "
        "variables d'environnement (`DATABASE_URL`, `APP_ENV`, `POSTGRES_*`), l'application "
        "n'écrit aucun état sur le disque du conteneur — toutes les données résident dans "
        "PostgreSQL — et ses journaux sont émis sur la sortie standard, collectée par "
        "Docker [22].",
    ], size=9.6)
    K.par(
        "**Extrait 1 — `Dockerfile` multi-étapes.** L'étage *builder* installe les "
        "dépendances dans `/opt/venv` ; l'étage *runtime* réutilise ce virtuel et "
        "n'embarque ni pip ni compilateur. L'utilisateur système `app` et le "
        "`HEALTHCHECK` sont déclarés dans l'image elle-même, ce qui rend le conteneur "
        "auto-vérifiable indépendamment de Compose.",
        space_after=2, keep_with_next=True)
    K.code_block([
        "# syntax=docker/dockerfile:1",
        "FROM python:3.12-slim AS builder",
        "ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \\",
        "    PIP_NO_CACHE_DIR=1",
        "WORKDIR /build",
        "RUN python -m venv /opt/venv",
        "ENV PATH=\"/opt/venv/bin:$PATH\"",
        "COPY requirements.txt .",
        "RUN pip install --no-cache-dir -r requirements.txt",
        "FROM python:3.12-slim AS runtime",
        "ENV PYTHONDONTWRITEBYTECODE=1 \\",
        "    PYTHONUNBUFFERED=1 \\",
        "    PATH=\"/opt/venv/bin:$PATH\"",
        "RUN groupadd --system app && useradd --system --gid app --create-home app",
        "WORKDIR /app",
        "COPY --from=builder /opt/venv /opt/venv",
        "COPY app ./app",
        "USER app",
        "EXPOSE 8000",
        "HEALTHCHECK --interval=15s --timeout=5s --start-period=15s --retries=3 \\",
        "    CMD [\"python\", \"-c\", \"import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status == 200 else 1)\"]",
        "CMD [\"uvicorn\", \"app.main:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]",
    ], label="Dockerfile (extrait : commentaires et lignes vides omis)", size=6.9)
    K.par(
        "**Extrait 2 — `docker-compose.prod.yml`.** La stack de production ne diffère de "
        "celle de développement que par l'origine de l'image (GHCR au lieu d'un build "
        "local), le nom du projet et le volume de données. Les variables obligatoires "
        "(`POSTGRES_PASSWORD`, `IMAGE_TAG`) utilisent la syntaxe `${…:?…}` de Compose, "
        "qui interrompt le démarrage si elles sont absentes.",
        space_after=2, keep_with_next=True)
    K.code_block([
        "name: taskflow-prod",
        "",
        "services:",
        "  db:",
        "    image: postgres:16-alpine",
        "    environment:",
        "      POSTGRES_USER: ${POSTGRES_USER:-taskflow}",
        "      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?POSTGRES_PASSWORD est obligatoire}",
        "      POSTGRES_DB: ${POSTGRES_DB:-taskflow}",
        "    volumes:",
        "      - taskflow_prod_db_data:/var/lib/postgresql/data",
        "    healthcheck:",
        "      test: [\"CMD-SHELL\", \"pg_isready -U ${POSTGRES_USER:-taskflow} -d ${POSTGRES_DB:-taskflow}\"]",
        "      interval: 5s",
        "      timeout: 5s",
        "      retries: 10",
        "    restart: unless-stopped",
        "    networks:",
        "      - taskflow-net",
        "",
        "  app:",
        "    image: ${IMAGE_TAG:?IMAGE_TAG est obligatoire}",
        "    environment:",
        "      DATABASE_URL: postgresql+psycopg://${POSTGRES_USER:-taskflow}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB:-taskflow}",
        "      APP_ENV: production",
        "    ports:",
        "      - \"${APP_PORT:-8010}:8000\"",
        "    depends_on:",
        "      db:",
        "        condition: service_healthy",
        "    restart: unless-stopped",
        "    networks:",
        "      - taskflow-net",
        "",
        "volumes:",
        "  taskflow_prod_db_data:",
        "",
        "networks:",
        "  taskflow-net:",
        "    driver: bridge",
    ], label="docker-compose.prod.yml (intégral)", size=6.9)

    K.h2("3.5 Environnements d'exécution et structure du dépôt")
    K.par(
        "Quatre environnements d'exécution coexistent, du poste de développement jusqu'à la "
        "production locale, chacun avec sa base de données, son image et sa commande de "
        "lancement ; le tableau 9 les récapitule. L'arborescence ci-dessous situe ensuite "
        "les fichiers clés du dépôt.",
        space_after=3)
    K.table_caption("Environnements d'exécution et configuration associée")
    K.make_table(
        ["Environnement", "Base de données", "Image", "Exécution"],
        [
            ["Local (Python)", "SQLite fichier par défaut", "—",
             "`uvicorn app.main:app --reload --port 8010`"],
            ["Docker développement", "PostgreSQL 16, volume `taskflow_dev_db_data`",
             "`taskflow:local` construite localement", "`docker compose up -d --build` (`taskflow-dev`)"],
            ["Intégration continue", "Service `postgres:16-alpine` (base `taskflow_test`)",
             "`taskflow:ci` (build + scan)", "GitHub Actions, runner `ubuntu-latest`"],
            ["Production locale", "PostgreSQL 16, volume `taskflow_prod_db_data`",
             "`ghcr.io/moramous-prog/taskflow-devops:sha-<commit>`",
             "`docker compose -f docker-compose.prod.yml up -d` (`taskflow-prod`)"],
        ],
        widths=[2.7, 4.5, 5.0, 4.8], font_size=7.7, align=["l", "l", "l", "l"],
        keep_together=True)
    K.code_block([
        "taskflow/",
        "├── .github/workflows/ci-cd.yml    # pipeline CI/CD (5 jobs)",
        "├── app/",
        "│   ├── main.py, config.py, database.py, models.py, schemas.py",
        "│   ├── routers/tasks.py          # endpoints REST /api/tasks et /api/stats",
        "│   └── static/                   # interface web (HTML, CSS, JavaScript)",
        "├── tests/                        # 37 tests pytest (santé, tâches)",
        "├── docs/RUNNER.md                # guide d'installation du runner self-hosted",
        "├── docs/screenshots/             # captures d'écran commentées",
        "├── rapport/                      # générateur du présent rapport",
        "├── livrables/                    # Rapport_TaskFlow_DevOps.docx / .pdf",
        "├── Dockerfile                    # image multi-étapes non-root",
        "├── docker-compose.yml            # stack de développement (taskflow-dev)",
        "├── docker-compose.prod.yml       # stack de production (taskflow-prod)",
        "├── pyproject.toml                # configuration Ruff et pytest",
        "└── requirements*.txt, .env.example, README.md",
    ], label="Structure du dépôt (extrait)", size=7.1)

    K.h2("3.6 Flux de travail local et reproductibilité")
    K.par(
        "Les mêmes contrôles que la CI peuvent être rejoués localement avec "
        "l'environnement virtuel du projet. Le chemin le plus court consiste à lancer la "
        "stack conteneurisée, puis les vérifications de qualité ; les commandes ci-dessous "
        "récapitulent ce flux, applicable sur Windows comme sur Linux.",
        space_after=2, keep_with_next=True)
    K.code_block([
        "# 1) Stack complète (application + PostgreSQL 16) sur http://localhost:8010",
        "docker compose up -d --build",
        "docker compose ps",
        "",
        "# 2) Vérifications de qualité (environnement virtuel Python 3.12)",
        "python -m venv .venv",
        "# Windows : .venv\\Scripts\\activate   |   Linux/macOS : source .venv/bin/activate",
        "pip install -r requirements-dev.txt",
        "ruff check .",
        "ruff format --check .",
        "pytest --cov=app --cov-report=term-missing",
        "",
        "# 3) Contrôles manuels de l'API",
        "curl http://localhost:8010/health",
        "curl http://localhost:8010/api/stats",
    ], label="Commandes de vérification locale", size=7.0)
    K.par(
        "En local, les tests s'exécutent sur SQLite en mémoire et atteignent 99,07 % de "
        "couverture ; sur PostgreSQL 16, ils descendent à 98,15 %, l'écart correspondant "
        "aux branches de création du moteur non empruntées selon le moteur choisi. Cette "
        "reproductibilité locale permet de corriger une erreur avant même de pousser, "
        "tandis que le runner GitHub Actions reste l'arbitre : un environnement neuf, "
        "sans état résiduel, garantit que le résultat observé est bien celui du dépôt.",
        space_after=4)


# ====================================================================== 4. HISTORIQUE GIT
def section_git_history():
    K.h1("4. Historique des commits Git")
    K.h2("4.1 Stratégie de versionnement")
    K.par(
        "Le dépôt `moramous-prog/taskflow-devops` est hébergé publiquement sur GitHub avec "
        "une seule branche de développement, `main`. Chaque étape fonctionnelle a fait "
        "l'objet d'un **commit atomique** : le dépôt reste cohérent après chaque validation, "
        "ce qui facilite la relecture et permet d'identifier précisément l'origine d'une "
        "régression. Les messages suivent la convention **Conventional Commits** [21] "
        "(`chore`, `feat`, `test`, `build`, `ci`, `docs`) : ils décrivent le type de "
        "changement, un périmètre optionnel et un résumé à l'infinitif. Cette discipline "
        "prépare aussi l'automatisation d'un journal de version (*changelog*) et le "
        "versionnement sémantique.",
        space_after=5)
    K.par(
        "L'identité Git configurée pour ce dépôt est "
        "`moramous-prog <258474545+moramous-prog@users.noreply.github.com>`, rattachée au "
        "compte GitHub `moramous-prog` : les commits sont ainsi associés au compte "
        "propriétaire du dépôt. Le paramètre "
        "`core.autocrlf` est désactivé afin de conserver des fins de ligne cohérentes entre "
        "Windows et Linux, en particulier pour les scripts PowerShell et le workflow YAML. "
        "L'historique a été réécrit avec `git filter-branch` (auteur et committer) pour "
        "corriger une identité initialement reliée à un autre compte, sans modifier les "
        "dates, les messages ni le contenu des commits. Les huit premiers commits ont été "
        "poussés le 27 décembre 2026 entre 11:26 et 11:34 ; le neuvième (`c2bf2ca`) ajoute le "
        "README, les captures et le guide de déploiement ; le dixième introduit le présent "
        "rapport. Le tableau 10 en donne le détail. La figure 3 montre la page d'accueil du "
        "dépôt public après le commit de documentation.",
        space_after=3)

    commits = _git_commits()
    fixed = ["f51a230", "28b4544", "5209f32", "e7294a0", "e28dfaf", "3f88dc5", "d04a096"]
    docs_commit = next((h for h, s in commits if s.startswith("docs: README")), "c2bf2ca")
    rows = [
        ["1", fixed[0], "chore: initialisation du dépôt et de l'outillage Python",
         "`.gitignore`, `.env.example`, `pyproject.toml`, dépendances",
         "Base propre, Ruff et pytest configurés"],
        ["2", fixed[1], "feat(api): API REST FastAPI de gestion de tâches",
         "Modèles, schémas, routeur `/api/tasks`, `/health`, page factice",
         "API vérifiée en local"],
        ["3", fixed[2], "feat(ui): interface web TaskFlow (HTML, CSS, JavaScript)",
         "`app/static/` : interface responsive, filtres et statistiques",
         "Interface fonctionnelle sur `/`"],
        ["4", fixed[3], "test: suite de tests pytest de l'API",
         "37 tests, fixtures SQLite en mémoire, couverture",
         "37 tests réussis, 99,07 % en local"],
        ["5", fixed[4], "build(docker): conteneurisation multi-étapes et Docker Compose",
         "`Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml`",
         "Build et stack dev validés (`/health` OK)"],
        ["6", fixed[5], "ci: pipeline GitHub Actions (lint, tests PostgreSQL, scan Trivy, push GHCR)",
         "`.github/workflows/ci-cd.yml` : jobs 1 à 4",
         "Lint, tests, scan et push automatisés"],
        ["7", fixed[6], "ci(cd): déploiement continu sur runner self-hosted et Docker Compose",
         "Job `deploy`, `docs/RUNNER.md`",
         "Déploiement réel validé : 5/5 jobs sur le run #3"],
        ["8", "09e16d2", "ci: ne déclencher le pipeline que sur les changements de code",
         "`paths-ignore` : `docs/**`, `livrables/**`, `rapport/**`, `**.md`",
         "Run #3 réussi (4 min 35 s), pipeline non relancé par la documentation"],
        ["9", docs_commit, "docs: README, captures commentées et guide de déploiement",
         "`README.md`, `docs/screenshots/` (14 captures), `.gitignore`",
         "Dépôt documenté, description et topics renseignés"],
        ["10", "ce rapport", "docs(rapport): générateur et rapport final",
         "`rapport/` (générateur python-docx), `livrables/` (.docx et .pdf)",
         "Rapport reproductible et versionné"],
    ]
    K.table_caption("Historique des commits de la branche main (27 décembre 2026)")
    K.make_table(
        ["#", "Hash", "Message de commit", "Contenu principal", "Résultat / vérification"],
        rows, widths=[0.55, 1.45, 4.45, 5.25, 5.3], font_size=7.1,
        align=["c", "c", "l", "l", "l"], first_col_bold=True, keep_together=False)
    K.par(
        "Le hash du dixième commit est visible sur la page *Commits* du dépôt : ce commit "
        "est celui qui introduit le générateur et le présent rapport.",
        size=8.3, color=K.MUTED, italic=True, space_after=4)

    K.figure("shot:14_github_repo.png", 15.2,
             "Page d'accueil du dépôt public moramous-prog/taskflow-devops : description, "
             "topics, README et arborescence.")

    K.h2("4.2 Analyse de la progression")
    K.par(
        "L'historique montre une construction incrémentale en **huit commits fonctionnels "
        "réalisés en moins de huit minutes** (de 11:26:52 à 11:34:11), suivant l'ordre "
        "logique du cycle de vie : outillage, application, interface, tests, "
        "conteneurisation, intégration continue, déploiement continu. Le commit `09e16d2` "
        "illustre l'optimisation continue du pipeline : le workflow ignore désormais les "
        "modifications de documentation afin de ne pas déclencher de déploiement inutile. "
        "Le dépôt compte 27 fichiers suivis avant l'ajout de la documentation et du rapport, "
        "et aucun secret n'a été commité. Le commit `c2bf2ca` (11:59:29), purement "
        "documentaire, n'a pas relancé le pipeline grâce à `paths-ignore`.",
        space_after=5)
    K.figure("shot:13_github_commits.png", 15.2,
             "Historique des commits sur la branche main (page GitHub du dépôt, 27/12/2026) : "
             "le run #3 est vert (5/5 jobs).")
    K.par(
        "La page GitHub confirme la traçabilité de chaque étape et associe à chaque commit "
        "un statut de pipeline. Cette correspondance entre un commit, une image taguée par "
        "son SHA et un déploiement constitue le fil conducteur de la chaîne : il est "
        "toujours possible de savoir **quel code tourne en production**.",
        space_after=4)

    K.h2("4.3 Lecture critique de l'historique et pistes d'amélioration")
    K.par(
        "L'historique obtenu présente plusieurs qualités : une branche unique `main` en "
        "intégration *trunk-based*, des commits atomiques dont le message suit "
        "Conventional Commits, et une correspondance directe entre un commit, une image "
        "GHCR taguée par son SHA et un déploiement. Cette organisation a un coût "
        "maîtrisé et facilite la traçabilité : le commit `09e16d2` correspond ainsi au "
        "tag `sha-09e16d2…` effectivement déployé lors du run #3.",
        space_after=5)
    K.par(
        "Elle comporte néanmoins des limites propres à un projet individuel. Aucune revue "
        "de code par un tiers n'a eu lieu et aucune *pull request* n'a été ouverte, alors "
        "que le workflow prévoit ce cas : sur une PR, seuls le lint, les tests et le "
        "build scanné s'exécutent, la publication et le déploiement étant réservés aux "
        "pushs sur `main`. Les commits ne sont pas signés cryptographiquement et les "
        "actions tierces sont référencées par version majeure (`@v7`, `@v4`) plutôt que "
        "par empreinte SHA. Enfin, l'historique a été réécrit deux fois : un `git commit "
        "--amend` suivi d'un `git push --force-with-lease` pour intégrer une correction "
        "avant publication, puis une réécriture complète des identités (`git filter-branch`) "
        "lors de la correction du compte GitHub associé aux commits. Acceptable sur une "
        "branche personnelle, cette pratique est proscrite sur une branche partagée.",
        space_after=5)
    K.par(
        "Plusieurs pratiques renforceraient cette discipline sans alourdir le flux : un "
        "fichier `CONTRIBUTING.md`, un modèle de *pull request*, des *hooks* pre-commit "
        "partageant Ruff, la signature des commits, le verrouillage des actions par SHA "
        "et un outil de génération de *changelog* exploitant les types Conventional "
        "Commits. Ces améliorations rejoignent les perspectives de la section 7.4.",
        space_after=4)


def build():
    section_introduction()
    section_concepts()
    section_architecture()
    section_git_history()
