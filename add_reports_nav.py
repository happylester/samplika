with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    content = f.read()

# Add Reports button after AI button
old_nav = """<button onclick="showView('ai')" class="btn btn-secondary"><i class="fas fa-robot mr-2"></i>AI Помощник</button>"""
new_nav = """<button onclick="showView('ai')" class="btn btn-secondary"><i class="fas fa-robot mr-2"></i>AI Помощник</button>
                    <button onclick="showView('reports')" class="btn btn-secondary"><i class="fas fa-file-alt mr-2"></i>Отчёты</button>"""

content = content.replace(old_nav, new_nav)

with open('/app/static/index.html', 'w', encoding='utf-16') as f:
    f.write(content)

print('Added Reports button')
