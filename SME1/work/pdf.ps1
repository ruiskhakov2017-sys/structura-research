$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try {
$doc=$word.Documents.Open((Join-Path $root '01_Executive_Summary_RU.docx'),$false,$true,$false)
$doc.ExportAsFixedFormat((Join-Path $root '01_Executive_Summary_RU.pdf'),17)
$doc.Close(0)
} finally {$word.Quit()}
pdftoppm -scale-to 830 -png 01_Executive_Summary_RU.pdf work/preview/p
pdfinfo 01_Executive_Summary_RU.pdf | Select-String 'Pages|size'
