import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Find the else block before final else and add withdrawals handling
old_else = '''} else {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.registry_number || '-') + '</td>';'''

new_else = '''} else if (reportData.withdrawals) {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.date || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.sample || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.series || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.quantity || 0) + ' шт</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.purpose || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.analysis_type || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.lab || '-') + '</td>';
                            } else {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.registry_number || '-') + '</td>';'''

if old_else in content:
    content = content.replace(old_else, new_else)
    
    with open('/tmp/index_final2.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_final2.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added withdrawals cell generation")
else:
    print("Pattern not found - checking alternative")
    # Try to find the exact location
    if "html += '<td class=\"px-4 py-2 text-sm whitespace-nowrap\">' + (s.registry_number" in content:
        print("Found registry_number line")
