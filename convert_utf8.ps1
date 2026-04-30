$bytes = [System.IO.File]::ReadAllBytes('C:\sample_registry\static\index_backup.html')
$text = [System.Text.Encoding]::UTF8.GetString($bytes)
[System.IO.File]::WriteAllText('C:\sample_registry\static\index_final.html', $text, [System.Text.Encoding]::UTF8)
Write-Host "Converted to UTF-8"
