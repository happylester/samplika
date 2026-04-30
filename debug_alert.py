import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add alert at start of function
old_func = "async function generateReport(type) {\n            console.log('=== generateReport called with:', type);"
new_func = "async function generateReport(type) {\n            alert('generateReport called: ' + type);\n            console.log('=== generateReport called with:', type);"

if old_func in content:
    content = content.replace(old_func, new_func)
    
    with open('/tmp/index_alert.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_alert.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added alert for debugging")
else:
    print("Pattern not found")
