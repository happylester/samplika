with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and replace the generateReport function
new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    if 'function generateReport(type) {' in line:
        # Skip until we find the closing brace of this function
        depth = 1
        i += 1
        while i < len(lines) and depth > 0:
            if '{' in lines[i]:
                depth += lines[i].count('{')
            if '}' in lines[i]:
                depth -= lines[i].count('}')
            i += 1
        
        # Insert new function
        new_func = """function generateReport(type) {
            (async () => {
                try {
                    const response = await fetch(`${API_URL}/withdrawals/reports`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ report_type: type })
                    });
                    const report = await response.json();
                    
                    if (!report.id) {
                        throw new Error('ID отчёта не получен');
                    }
                    
                    const reportData = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                    
                    document.getElementById('report-result').classList.remove('hidden');
                    
                    let displayHTML = '';
                    if (reportData.summary) {
                        displayHTML += '<div class="mb-4"><strong>Сводка:</strong><pre class="bg-dark-900 p-3 rounded mt-2 whitespace-pre-line">' + reportData.summary + '</pre></div>';
                    }
                    
                    if (reportData.content) {
                        let contentObj;
                        try {
                            contentObj = typeof reportData.content === 'string' ? JSON.parse(reportData.content) : reportData.content;
                            displayHTML += '<strong>Данные:</strong><pre class="bg-dark-800 p-4 rounded text-sm overflow-auto max-h-96 whitespace-pre">' + JSON.stringify(contentObj, null, 2).replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>';
                        } catch (e) {
                            displayHTML += '<pre class="bg-dark-800 p-4 rounded text-sm overflow-auto max-h-96">' + String(reportData.content).replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</pre>';
                        }
                    }
                    
                    document.getElementById('report-content').innerHTML = displayHTML;
                } catch (error) {
                    alert('Ошибка генерации отчёта: ' + error.message);
                }
            })();
        }
"""
        new_lines.append(new_func)
        continue
    new_lines.append(line)
    i += 1

with open('/app/static/index.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Fixed!')
