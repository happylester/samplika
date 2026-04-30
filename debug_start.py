import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add console.log at the very start of generateReport
old_func = "async function generateReport(type) {"
new_func = "async function generateReport(type) {\n            console.log('=== generateReport called with:', type);"

if old_func in content:
    content = content.replace(old_func, new_func)
    
    with open('/tmp/index_debug_start.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_debug_start.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added console.log at start of generateReport")
else:
    print("Function not found")
