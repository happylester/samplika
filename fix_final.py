import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# The variable is 'data' but we replaced some references to 'content' incorrectly
# Need to change 'content.samples' back to 'data.samples'
replacements = [
    ('content.samples && Array.isArray(content.samples)', 'data.samples && Array.isArray(data.samples)'),
    ('content.samples.forEach', 'data.samples.forEach'),
    ('content.summary', 'data.summary'),
    ('content.forecast', 'data.forecast'),
    ('content.recommendations', 'data.recommendations'),
]

for old, new in replacements:
    if old in content:
        content = content.replace(old, new)
        print(f"Fixed: {old} -> {new}")

with open('/tmp/index_fixed4.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_fixed4.html', 'samplika_api:/app/static/index.html'], check=True)
print("Done! Fixed variable consistency - all should be 'data' now")
