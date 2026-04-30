import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add a simple test function at the very beginning of script
old_script = "<script>"
new_script = "<script>\n        function testAlert() { alert('Test works!'); }\n"

if old_script in content:
    content = content.replace(old_script, new_script, 1)  # Replace only first occurrence
    
    with open('/tmp/index_test.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_test.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added testAlert function")
else:
    print("Script tag not found")
