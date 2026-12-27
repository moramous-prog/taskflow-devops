# -*- coding: utf-8 -*-
"""Couverture, résumé et table des matières du rapport TaskFlow."""
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.shared import Cm, Pt

import docx_kit as K


def _tight_cell(cell, w_cm, left=0, right=90):
    cell.width = Cm(w_cm)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    tcpr = cell._tc.get_or_add_tcPr()
    mar = K.OxmlElement("w:tcMar")
    for side, val in (("top", 50), ("bottom", 50), ("left", left), ("right", right)):
        el = K.OxmlElement(f"w:{side}")
        el.set(K.qn("w:w"), str(val))
        el.set(K.qn("w:type"), "dxa")
        mar.append(el)
    tcpr.append(mar)


def build_cover():
    p = K.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.alignment = K._ALIGN["center"]
    p.add_run().add_picture(str(K.ASSETS / "cover.png"), width=Cm(K.W_CM))

    K.spacer(22)
    K.par("RAPPORT DE PROJET  ·  INGÉNIERIE DEVOPS", size=9.5, color=K.BLUE, bold=True,
          align="left", space_after=6, line_spacing=1.0)
    K.par("TaskFlow", size=38, color=K.NAVY, bold=True, align="left",
          space_after=3, line_spacing=0.98)
    K.par("Conception et mise en œuvre d'une chaîne DevOps complète : Git, intégration continue, "
          "conteneurisation Docker et déploiement continu automatisé",
          size=13.8, color=K.MUTED, align="left", space_after=13, line_spacing=1.15)

    # filet accent
    bar = K.doc.add_table(rows=1, cols=1)
    bar.alignment = WD_TABLE_ALIGNMENT.LEFT
    bar.autofit = False
    K._table_fixed(bar)
    K._no_borders(bar)
    cell = bar.rows[0].cells[0]
    cell.width = Cm(4.2)
    K._shade(cell, K.H_TEAL)
    bar.rows[0].height = Cm(0.14)
    bar.rows[0].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    bar.columns[0].width = Cm(4.2)
    K.spacer(20)

    meta = [
        ("Auteure", "moramous-prog"),
        ("Formation", "Master IGov — Semestre 3"),
        ("Module", "Ingénierie DevOps"),
        ("Année universitaire", "2026 – 2027"),
        ("Dépôt GitHub", "https://github.com/moramous-prog/taskflow-devops"),
        ("Date de remise", "27 décembre 2026  ·  version 1.0"),
    ]
    table = K.doc.add_table(rows=len(meta), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    K._table_fixed(table)
    K._no_borders(table)
    for i, (label, value) in enumerate(meta):
        row = table.rows[i]
        K._row_props(row, cant_split=True)
        c0, c1 = row.cells
        _tight_cell(c0, 4.2, left=0, right=90)
        _tight_cell(c1, 12.8, left=0, right=40)
        table.columns[0].width = Cm(4.2)
        table.columns[1].width = Cm(12.8)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.line_spacing = 1.0
        r = p0.add_run(label.upper())
        r.font.name = K.BODY_FONT
        r.font.size = Pt(7.8)
        r.font.bold = True
        r.font.color.rgb = K.MUTED
        K._set_run_fonts(r, K.BODY_FONT)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.line_spacing = 1.0
        r = p1.add_run(value)
        r.font.name = K.BODY_FONT
        r.font.size = Pt(10.2)
        r.font.color.rgb = K.NAVY
        if i == 0:
            r.font.color.rgb = K.AMBER
            r.font.bold = True
        K._set_run_fonts(r, K.BODY_FONT)

    K.par(
        "Document rédigé à partir du code source, du pipeline GitHub Actions et des journaux "
        "d'exécution du projet. Les captures et mesures présentées correspondent au run #3 "
        "du pipeline, exécuté le 27 décembre 2026.",
        size=8.4, color=K.MUTED, italic=True, align="left", space_before=120,
        space_after=0, line_spacing=1.1)
    K.page_break()


def build_resume():
    K.front_title("Résumé")
    K.par(
        "Ce rapport présente la conception et la mise en œuvre d'une **chaîne DevOps complète** "
        "autour de **TaskFlow**, une application web de gestion de tâches développée pour les "
        "besoins du projet. L'objectif est de couvrir l'ensemble du cycle de vie du logiciel, "
        "du poste du développeur jusqu'au déploiement en production, en automatisant les étapes "
        "de vérification, de construction, de publication et de mise en service. Le travail "
        "s'appuie exclusivement sur des **solutions open source** ou gratuites : Git, GitHub, "
        "GitHub Actions, Docker, Docker Compose, PostgreSQL, FastAPI, pytest, Ruff, Trivy et "
        "GitHub Container Registry (GHCR).",
        space_after=6)
    K.par(
        "L'application TaskFlow expose une **API REST** documentée automatiquement (FastAPI, "
        "SQLAlchemy 2, Pydantic, PostgreSQL 16) et une interface web statique (HTML, CSS, "
        "JavaScript). Le code est versionné sur un dépôt GitHub public organisé en **commits "
        "atomiques** suivant la convention *Conventional Commits* : outillage, API, interface, "
        "tests, conteneurisation, intégration continue, déploiement continu, puis documentation. "
        "Le pipeline **CI/CD** comporte cinq jobs enchaînés : contrôle de style et de formatage "
        "(Ruff), **37 tests automatisés** exécutés sur un service PostgreSQL 16 avec un seuil de "
        "couverture de 85 %, construction de l'image Docker multi-étapes et analyse de "
        "vulnérabilités (Trivy), publication de l'image sur GHCR avec des tags immuables "
        "`sha-<commit>` et `latest`, puis **déploiement continu** sur un runner GitHub Actions "
        "self-hosted Windows avec Docker Compose et smoke test de santé.",
        space_after=6)
    K.par(
        "Les résultats observés confirment le bon fonctionnement de la chaîne : **5 jobs sur 5 "
        "réussis** en **4 min 35 s** lors du dernier run, **37 tests réussis** avec une "
        "couverture de **98,15 %** en intégration continue, **0 vulnérabilité CRITICAL/HIGH** "
        "détectée par Trivy sur les 26 cibles analysées, image publiée sur GHCR et application "
        "déployée automatiquement puis vérifiée sur `http://localhost:8010`. Le rapport décrit "
        "également les difficultés rencontrées (ports occupés, exécution du runner dans la "
        "session Docker Desktop, gestion des secrets et des encodages, scan non bloquant), "
        "leurs solutions, ainsi que les perspectives d'évolution : environnement de staging, "
        "scan bloquant, observabilité, migrations de schéma et orchestration Kubernetes. "
        "L'analyse est complétée par les principes de sécurité de la chaîne "
        "d'approvisionnement, une lecture critique des métriques et un retour d'expérience.",
        space_after=8)
    K.par("**Mots-clés :** DevOps, intégration continue, déploiement continu, Git, GitHub "
          "Actions, Docker, Docker Compose, GHCR, Trivy, FastAPI, PostgreSQL, runner "
          "self-hosted, automatisation.",
          size=9.6, space_after=8)

    K.callout(
        "Ce que démontre le projet",
        "Un commit poussé sur `main` déclenche automatiquement le lint, les tests sur "
        "PostgreSQL, le build et le scan de l'image, sa publication dans un registre et son "
        "déploiement sur la machine cible, sans aucune intervention manuelle. Chaque étape "
        "produit un artefact ou un journal vérifiable (couverture XML, rapport Trivy, image "
        "taguée par commit, sortie du smoke test).",
        fill=K.H_LIGHT_TEAL, accent=K.H_TEAL, size=9.2)
    K.page_break()


def build_toc():
    K.front_title("Table des matières")
    K.add_toc_field()
    K.spacer(10)
    K.par("Les numéros de page et les intitulés sont mis à jour automatiquement par Word "
          "lors de l'ouverture du document (champ TOC).",
          size=8.4, color=K.MUTED, italic=True, align="left", space_after=0)
    K.page_break()


def build():
    build_cover()
    build_resume()
    build_toc()
