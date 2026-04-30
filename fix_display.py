with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    content = f.read()

# Find and replace the display line
old_line = "document.getElementById('report-content').textContent = content.content || JSON.stringify(content, null, 2);"

new_line = """const summary = reportData.summary || '';
                    const contentStr = reportData.content || JSON.stringify(reportData, null, 2);
                    let displayContent = summary ? '<div class="mb-4"><strong>Сводка:</strong><pre class="bg-dark-900 p-3 rounded mt-2 whitespace-pre-line">' + summary + '</pre></div>' : '';
                    try {
                        const contentObj = typeof contentStr === 'string' ? JSON.parse(contentStr) : contentStr;
                        displayContent += '<strong>Данные:</strong><pre class="bg-dark-800 p-4 rounded text-sm overflow-auto max-h-96 whitespace-pre">' + JSON.stringify(contentObj, null, 2).replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>';
                    } catch (e) {
                        displayContent += '<pre class="bg-dark-800 p-4 rounded text-sm overflow-auto max-h-96">' + String(contentStr).replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>';
                    }
                    document.getElementById('report-content').innerHTML = displayContent;"""

if old_line in content:
    content = content.replace(old_line, new_line)
    with open('/app/static/index.html', 'w', encoding='utf-16') as f:
        f.write(content)
    print('Fixed display line')
else:
    print('Line not found')
