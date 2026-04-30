import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix all </div> to </td> in the series table template
# Only in the specific area
old_lines = """<td class="px-6 py-4">${s.registry_number}</div>
                        <td class="px-6 py-4">${s.batch_number}</div>
                        <td class="px-6 py-4">${new Date(s.release_date).toLocaleDateString()}</div>
                        <td class="px-6 py-4">${new Date(s.expiration_date).toLocaleDateString()}</div>
                        <td class="px-6 py-4"><span class="px-2 py-1 bg-green-600/20 text-green-400 rounded text-sm">${s.status}</span></div>"""

new_lines = """<td class="px-6 py-4">${s.registry_number}</td>
                        <td class="px-6 py-4">${s.batch_number}</td>
                        <td class="px-6 py-4">${new Date(s.release_date).toLocaleDateString()}</td>
                        <td class="px-6 py-4">${new Date(s.expiration_date).toLocaleDateString()}</td>
                        <td class="px-6 py-4"><span class="px-2 py-1 bg-green-600/20 text-green-400 rounded text-sm">${s.status}</span></td>"""

if old_lines in content:
    content = content.replace(old_lines, new_lines)
    with open('/tmp/index_td_fix.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_td_fix.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed </div> to </td> in series table")
else:
    print("Pattern not found")
