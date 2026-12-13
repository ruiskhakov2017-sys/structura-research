$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try {
$doc=$word.Documents.Open((Join-Path $root '06_Аналитический_отчёт.docx'),$false,$true,$false)
$doc.ExportAsFixedFormat((Join-Path $root '07_Аналитический_отчёт.pdf'),17)
$doc.Close(0)
} finally {$word.Quit()}
pdftoppm -scale-to 830 -png 07_Аналитический_отчёт.pdf work/preview/p
pdfinfo 07_Аналитический_отчёт.pdf | Select-String 'Pages|size'

