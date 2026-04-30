import subprocess

# Read the file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True)
content = result.stdout

# AI button to add
ai_button = '''<button onclick="window.location.href='/ai'" class="btn btn-primary">
                        <i class="fas fa-robot mr-2"></i>AI Помощник
                    </button>'''

# Find position after reports button
search_text = """<button onclick="showView('reports')" class="btn btn-secondary">
                        <i class="fas fa-file-alt mr-2"></i>Отчёты
                    </button>"""

if search_text in content:
    content = content.replace(search_text, search_text + '\n                    ' + ai_button)
    
    # Write back
    with open('/tmp/index_new.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    # Copy to container
    with open('/tmp/index_new.html', 'rb') as f:
        subprocess.run(['docker', 'cp', '/tmp/index_new.html', 'samplika_api:/app/static/index.html'])
    
    print('AI button added successfully!')
else:
    print('Reports button not found!')
