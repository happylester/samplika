# Write HTML content directly in container
html_content = """<!DOCTYPE html>
<html lang="ru" class="dark">
<head>
    <meta charset="UTF-8">
    <title>Samplika - Учёт контрольных образцов</title>
</head>
<body>
    <h1>Тест</h1>
</body>
</html>"""

with open('/app/static/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)
print("Written successfully")

# Verify
with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()
    print("Content:", content[:100])
    if "Учёт" in content:
        print("SUCCESS: Russian text is correct!")
    else:
        print("ERROR: Russian text is corrupted")
