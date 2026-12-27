# Exporte le rapport Word en PDF (lecture seule, sans modification du DOCX).
# A executer apres update_toc.ps1, dans une commande PowerShell distincte.
# Strategie : LibreOffice en mode headless s'il est installe (variable SOFFICE_PATH,
# PATH ou emplacement standard), sinon Word COM.
# Usage : powershell -ExecutionPolicy Bypass -File rapport/export_pdf.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
$docx = Join-Path $root "livrables\Rapport_TaskFlow_DevOps.docx"
$pdf  = Join-Path $root "livrables\Rapport_TaskFlow_DevOps.pdf"
if (-not (Test-Path $docx)) { throw "Document introuvable : $docx" }
if (Test-Path $pdf) { Remove-Item $pdf -Force }

# --- 1) LibreOffice headless (recommande : pas de dependance a une session Word) ---
$candidates = @($env:SOFFICE_PATH)
$cmd = Get-Command soffice.com -ErrorAction SilentlyContinue
if (-not $cmd) { $cmd = Get-Command soffice -ErrorAction SilentlyContinue }
if ($cmd) { $candidates += $cmd.Source }
$candidates += @(
    "C:\Program Files\LibreOffice\program\soffice.com",
    "C:\Program Files (x86)\LibreOffice\program\soffice.com"
)
$soffice = $candidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if ($soffice) {
    $profileDir = Join-Path $env:TEMP "taskflow_lo_profile"
    $profile = "file:///" + ($profileDir -replace "\\", "/")
    & $soffice --headless --norestore "-env:UserInstallation=$profile" `
        --convert-to "pdf:writer_pdf_Export" --outdir (Split-Path $pdf) $docx | Out-Host
    if (-not (Test-Path $pdf)) { throw "LibreOffice n'a pas produit le PDF : $pdf" }
    Write-Output "PDF exporte (LibreOffice) : $pdf"
    return
}

# --- 2) Repli : Word COM ---
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx, $false, $true)
    # Export PDF (17 = wdExportFormatPDF), arguments minimaux.
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close($false)
    Write-Output "PDF exporte (Word)       : $pdf"
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
