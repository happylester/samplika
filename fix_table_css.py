import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix table display - remove inline styles that might conflict with Tailwind
old_table = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700 border-collapse" style="display: table; width: 100%;">'
new_table = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-600">'

if old_table in content:
    content = content.replace(old_table, new_table)
    
# Fix tbody
old_tbody = '<tbody class="bg-dark-800 divide-y divide-dark-700" style="display: table-row-group;">'
new_tbody = '<tbody class="bg-dark-800 divide-y divide-dark-600">'

if old_tbody in content:
    content = content.replace(old_tbody, new_tbody)

# Fix tr - remove inline style
old_tr = "html += '<tr style=\"display: table-row;\">';"
new_tr = "html += '<tr class=\"hover:bg-dark-700 transition-colors\">';"

if old_tr in content:
    content = content.replace(old_tr, new_tr)

# Fix td - remove inline style
old_td = '<td class="px-4 py-2 text-sm" style="display: table-cell;">'
new_td = '<td class="px-4 py-2 text-sm whitespace-nowrap">'

if old_td in content:
    content = content.replace(old_td, new_td)

with open('/tmp/index_table_fix.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_table_fix.html', 'samplika_api:/app/static/index.html'], check=True)
print("Fixed table CSS - removed conflicting inline styles")
