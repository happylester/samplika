import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Remove the wrong if block and keep only the table generation
old_block = """if (reportData.samples && Array.isArray(reportData.samples)) {
                    html = '<div class="whitespace-pre-wrap">' + data.content + '</div>';
                } else if (data.samples && Array.isArray(data.samples)) {"""

new_block = """if (reportData.samples && Array.isArray(reportData.samples)) {"""

if old_block in content:
    content = content.replace(old_block, new_block)
    with open('/tmp/index_fixed5.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_fixed5.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed! Removed duplicate condition")
else:
    print("Block not found exactly")
