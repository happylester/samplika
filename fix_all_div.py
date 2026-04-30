import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix all </div></div> to </td></tr>
content = content.replace('</div></div>', '</td></tr>')

with open('/tmp/index_fix_all.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_fix_all.html', 'samplika_api:/app/static/index.html'], check=True)
print("Fixed all </div></div> to </td></tr>")
