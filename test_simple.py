import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace the entire table generation with simple text output first
old_block = '''if (items && Array.isArray(items) && items.length > 0) {
                        // Use div-based layout for better compatibility
                        html = '<div style="overflow-x:auto;">';
                        // Header
                        html += '<div style="display:flex;background-color:#374151;font-weight:bold;font-size:12px;color:#d1d5db;">';'''

new_block = '''if (items && Array.isArray(items) && items.length > 0) {
                        // Simple text output for testing
                        html = '<h4 class="font-bold mb-2">Найдено записей: ' + items.length + '</h4><pre class="bg-dark-700 p-4 rounded text-sm overflow-auto max-h-96">';
                        html += JSON.stringify(items, null, 2);
                        html += '</pre>';'''

if old_block in content:
    content = content.replace(old_block, new_block)
    
    # Also remove the table closing code
    old_close = "html += '</div></div>';"
    new_close = ""
    content = content.replace(old_close, new_close)
    
    with open('/tmp/index_simple.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_simple.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Replaced table with simple JSON output for testing")
else:
    print("Block not found")
