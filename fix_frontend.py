with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the generateReport function and replace it
old_start = "function generateReport(type) {"
old_end = "                alert('Ошибка генерации отчёта: ' + error.message);"

start_idx = content.find(old_start)
if start_idx == -1:
    print("Function not found")
    exit(1)

# Find the end of the function (closing brace after alert)
end_idx = content.find(old_end, start_idx)
if end_idx == -1:
    print("End not found")
    exit(1)

end_idx = content.find("}", end_idx) + 1

new_func = """async function generateReport(type) {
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
        }"""

new_content = content[:start_idx] + new_func + content[end_idx:]

with open('/app/static/index.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('Fixed!')
