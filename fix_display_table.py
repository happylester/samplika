import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Use simpler table structure with display: table-row for tr
old_tr = "html += '<tr class=\"hover:bg-dark-700 transition-colors border-b border-dark-600\">';"
new_tr = "html += '<tr style=\"display:table-row;\">';"

if old_tr in content:
    content = content.replace(old_tr, new_tr)

# Add display:table-cell to all td elements
old_td = '<td class="px-4 py-2 text-sm whitespace-nowrap">'
new_td = '<td class="px-4 py-2 text-sm" style="display:table-cell;">'

if old_td in content:
    content = content.replace(old_td, new_td)

# Add display:table-header-group and display:table-row-group
old_thead = '<thead class="bg-dark-700"><tr class="border-b border-dark-600">'
new_thead = '<thead class="bg-dark-700" style="display:table-header-group;"><tr>'

if old_thead in content:
    content = content.replace(old_thead, new_thead)

old_tbody = '<tbody class="bg-dark-800">'
new_tbody = '<tbody class="bg-dark-800" style="display:table-row-group;">'

if old_tbody in content:
    content = content.replace(old_tbody, new_tbody)

with open('/tmp/index_display.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_display.html', 'samplika_api:/app/static/index.html'], check=True)
print("Added explicit display styles for table")
