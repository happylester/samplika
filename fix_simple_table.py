import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace the entire table generation with simple HTML that doesn't rely on Tailwind
old_table_start = '''html = '<div class="overflow-x-auto"><table class="min-w-full border-collapse">';
                        html += '<thead class="bg-dark-700" style="display:table-header-group;"><tr>';'''

new_table_start = '''html = '<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;">';
                        html += '<thead><tr style="background-color:#374151;">';'''

if old_table_start in content:
    content = content.replace(old_table_start, new_table_start)

# Fix th styling
old_th = '<th class="px-4 py-3 text-left text-xs font-bold text-gray-300 uppercase border-b border-dark-600">'
new_th = '<th style="padding:12px 16px;text-align:left;font-size:12px;font-weight:bold;color:#d1d5db;border-bottom:1px solid #4b5563;">'

if old_th in content:
    content = content.replace(old_th, new_th)

# Fix tbody
old_tbody = '<tbody class="bg-dark-800" style="display:table-row-group;">'
new_tbody = '<tbody style="background-color:#1f2937;">'

if old_tbody in content:
    content = content.replace(old_tbody, new_tbody)

# Fix td styling  
old_td = '<td class="px-4 py-2 text-sm" style="display:table-cell;">'
new_td = '<td style="padding:8px 16px;font-size:14px;border-bottom:1px solid #374151;">'

if old_td in content:
    content = content.replace(old_td, new_td)

# Fix tr
old_tr = "html += '<tr style=\"display:table-row;\">';"
new_tr = "html += '<tr style=\"display:table-row;\">';"

# Already correct, but let's verify the structure
if old_tr not in content:
    # Try alternative
    old_tr2 = "html += '<tr class=\"hover:bg-dark-700 transition-colors border-b border-dark-600\">';"
    if old_tr2 in content:
        content = content.replace(old_tr2, "html += '<tr style=\"display:table-row;\">';")

with open('/tmp/index_simple_table.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_simple_table.html', 'samplika_api:/app/static/index.html'], check=True)
print("Replaced table with simple inline styles")
