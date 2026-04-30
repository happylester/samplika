# Read the backup file as UTF-8
$content = Get-Content 'C:\sample_registry\static\index_backup.html' -Raw -Encoding UTF8

# Write it as pure UTF-8 without BOM
$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText('C:\sample_registry\static\index_utf8_clean.html', $content, $utf8NoBom)

Write-Host "Converted to UTF-8 without BOM"
