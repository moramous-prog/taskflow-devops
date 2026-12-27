# Met a jour le sommaire et les champs (PAGE / NUMPAGES) du rapport, puis enregistre le DOCX.
# A executer avant export_pdf.ps1, dans une commande PowerShell distincte.
# Usage : powershell -ExecutionPolicy Bypass -File rapport/update_toc.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
$docx = Join-Path $root "livrables\Rapport_TaskFlow_DevOps.docx"
if (-not (Test-Path $docx)) { throw "Document introuvable : $docx" }

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx, $false, $false)
    $doc.Fields.Update() | Out-Null
    if ($doc.TablesOfContents.Count -gt 0) { $doc.TablesOfContents(1).Update() }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)  # 2 = wdStatisticPages
    $doc.Save()
    $doc.Close($false)
    Write-Output "DOCX enregistre : $docx ($pages pages)"
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
