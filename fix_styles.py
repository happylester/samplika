import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add display: table and proper styling
old = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700">'
new = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700 border-collapse" style="display: table; width: 100%;">'

if old in content:
    content = content.replace(old, new)
    
    # Also add style to tbody and tr
    old_tbody = '<tbody class="bg-dark-800 divide-y divide-dark-700">'
    new_tbody = '<tbody class="bg-dark-800 divide-y divide-dark-700" style="display: table-row-group;">'
    content = content.replace(old_tbody, new_tbody)
    
    old_tr = "html += '<tr>';"
    new_tr = "html += '<tr style=\"display: table-row;\">';"
    content = content.replace(old_tr, new_tr)
    
    old_td = '<td class="px-4 py-2 text-sm">'
    new_td = '<td class="px-4 py-2 text-sm" style="display: table-cell;">'
    content = content.replace(old_td, new_td)
    
    with open('/tmp/index_styled.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_styled.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added explicit table styles")
else:
    print("Pattern not found")
