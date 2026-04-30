import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix table to ensure proper row display - add border-collapse and proper cell spacing
old_table = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-600">'
new_table = '<div class="overflow-x-auto"><table class="min-w-full border-collapse">'

if old_table in content:
    content = content.replace(old_table, new_table)

# Fix thead
old_thead = '<thead class="bg-dark-700"><tr>'
new_thead = '<thead class="bg-dark-700"><tr class="border-b border-dark-600">'

if old_thead in content:
    content = content.replace(old_thead, new_thead)

# Fix tbody
old_tbody = '<tbody class="bg-dark-800 divide-y divide-dark-600">'
new_tbody = '<tbody class="bg-dark-800">'

if old_tbody in content:
    content = content.replace(old_tbody, new_tbody)

# Fix tr - add border
old_tr = "html += '<tr class=\"hover:bg-dark-700 transition-colors\">';"
new_tr = "html += '<tr class=\"hover:bg-dark-700 transition-colors border-b border-dark-600\">';"

if old_tr in content:
    content = content.replace(old_tr, new_tr)

# Fix th - add padding and border
old_th = '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">'
new_th = '<th class="px-4 py-3 text-left text-xs font-bold text-gray-300 uppercase border-b border-dark-600">'

if old_th in content:
    content = content.replace(old_th, new_th)

with open('/tmp/index_table_final.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_table_final.html', 'samplika_api:/app/static/index.html'], check=True)
print("Fixed table CSS for proper row display")
