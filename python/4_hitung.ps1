# Hitung ulang di Excel, simpan nilainya, dan tulis hasil lembar penting ke JSON
$ErrorActionPreference = 'Stop'; $r = Split-Path $PSScriptRoot; $f = Join-Path $r 'files\lahan-tali-asih-ppm.xlsx'
$x = New-Object -ComObject Excel.Application; $x.Visible = $false; $x.DisplayAlerts = $false
try { $w = $x.Workbooks.Open($f); $x.CalculateFull(); $w.Sheets(1).Activate(); $w.Save(); $w.Close($false) } finally { $x.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($x) }
