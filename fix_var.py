import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace 'data.' with 'content.' in the report formatting section
# Only in the generateReport function
old_checks = [
    'data.samples && Array.isArray(data.samples)',
    'data.summary || data.forecast || data.recommendations',
    'if (data.summary)',
    'if (data.forecast)',
    'if (data.recommendations)',
    'data.samples.forEach',
]

new_checks = [
    'content.samples && Array.isArray(content.samples)',
    'content.summary || content.forecast || content.recommendations',
    'if (content.summary)',
    'if (content.forecast)',
    'if (content.recommendations)',
    'content.samples.forEach',
]

for old, new in zip(old_checks, new_checks):
    if old in content:
        content = content.replace(old, new)
        print(f"Replaced: {old} -> {new}")

with open('/tmp/index_fixed2.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_fixed2.html', 'samplika_api:/app/static/index.html'], check=True)
print("Done! Fixed variable names from 'data' to 'content'")
