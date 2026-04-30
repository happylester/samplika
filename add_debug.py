import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add console.log to debug
old_line = "const data = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());"
new_line = """const data = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                console.log('Report data received:', data);
                console.log('Has samples?', data.samples, Array.isArray(data.samples));"""

if old_line in content:
    content = content.replace(old_line, new_line)
    with open('/tmp/index_debug.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_debug.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added console.log for debugging!")
else:
    print("Line not found")
