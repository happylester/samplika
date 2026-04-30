$bytes = [System.IO.File]::ReadAllBytes('C:\sample_registry\static\index_backup.html')
$utf8 = New-Object System.Text.UTF8Encoding $false
$text = $utf8.GetString($bytes)
$utf8.WriteAllText('C:\sample_registry\static\index_utf8_final.html', $text)
Write-Output 'Converted successfully'
