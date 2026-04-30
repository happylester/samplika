with open('/app/static/index.html', 'r') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "document.getElementById('report-content').textContent = content.content" in line:
        lines[i] = "                const reportContent = content.content || JSON.stringify(content, null, 2);\n"
        lines.insert(i+1, "                const summary = content.summary || '';\n")
        lines.insert(i+2, "                const displayContent = summary ? '<div class=\"mb-4\"><strong>Сводка:</strong><pre class=\"bg-dark-900 p-3 rounded mt-2\">' + summary + '</pre></div>' : '';\n")
        lines.insert(i+3, "                document.getElementById('report-content').innerHTML = displayContent + '<pre class=\"bg-dark-800 p-4 rounded text-sm overflow-auto max-h-96\">' + reportContent.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>';\n")
        break

with open('/app/static/index.html', 'w') as f:
    f.writelines(lines)

print('Done!')
