import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix remaining data. references to reportData.
replacements = [
    ("data.summary + '</p></div>'", "reportData.summary + '</p></div>'"),
    ("data.forecast + '</p></div>'", "reportData.forecast + '</p></div>'"),
    ("data.recommendations + '</p></div>'", "reportData.recommendations + '</p></div>'"),
]

for old, new in replacements:
    if old in content:
        content = content.replace(old, new)
        print(f"Fixed: {old[:50]}...")

with open('/tmp/index_final.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_final.html', 'samplika_api:/app/static/index.html'], check=True)
print("Done! All report types should now display correctly")
