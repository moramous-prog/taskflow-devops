# -*- coding: utf-8 -*-
"""Génère le rapport Word TaskFlow (livrables/Rapport_TaskFlow_DevOps.docx).

Prérequis :
  - rapport/assets/cover.png, fig_devops_loop.png, fig_pipeline.png, fig_architecture.png
  - docs/screenshots/01_application.png … 14_github_repo.png

Ensuite :
  powershell -ExecutionPolicy Bypass -File rapport/update_toc.ps1
  powershell -ExecutionPolicy Bypass -File rapport/export_pdf.ps1
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import content_body as B1   # noqa: E402
import content_body2 as B2  # noqa: E402
import content_front as F   # noqa: E402
import docx_kit as K        # noqa: E402


def main():
    K.setup_document()
    F.build()
    B1.build()
    B2.build()
    cp = K.doc.core_properties
    cp.last_modified_by = "moramous-prog"
    cp.language = "fr-FR"
    K.doc.save(str(K.OUT))
    print(f"Rapport écrit : {K.OUT}")
    print(f"Figures : {K.FIG} | Tableaux : {K.TAB}")


if __name__ == "__main__":
    main()
