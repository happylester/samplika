import subprocess

script = '''
with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the generateReport function
old_code = """async function generateReport(type) {
            try {
                const report = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                }).then(r => r.json());

                const content = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                
                document.getElementById('report-result').classList.remove('hidden');
                document.getElementById('report-content').textContent = content.content || JSON.stringify(content, null, 2);
            } catch (error) {
                alert('Ошибка генерации отчёта: ' + error.message);
            }
        }"""

new_code = """async function generateReport(type) {
            try {
                const report = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                }).then(r => r.json());

                const data = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                
                document.getElementById('report-result').classList.remove('hidden');
                
                // Format the report content
                let html = '';
                if (data.content) {
                    html = '<div class="whitespace-pre-wrap">' + data.content + '</div>';
                } else if (data.samples && Array.isArray(data.samples)) {
                    html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700">';
                    html += '<thead class="bg-dark-700"><tr>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Статус</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Локация</th>';
                    html += '</tr></thead><tbody class="bg-dark-800 divide-y divide-dark-700">';
                    data.samples.forEach(s => {
                        html += '<tr>';
                        html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';
                        html += '<td class="px-4 py-2 text-sm">' + (s.name || '-') + '</td>';
                        html += '<td class="px-4 py-2 text-sm">' + (s.sample_number || '-') + '</td>';
                        html += '<td class="px-4 py-2 text-sm">' + (s.current_quantity || 0) + ' ' + (s.unit || '') + '</td>';
                        html += '<td class="px-4 py-2 text-sm"><span class="px-2 py-1 text-xs rounded-full ' + 
                            (s.status === 'expired' ? 'bg-red-600/20 text-red-400' : 
                             s.status === 'DEPLETED' ? 'bg-orange-600/20 text-orange-400' : 
                             'bg-green-600/20 text-green-400') + '">' + (s.status || '-') + '</span></td>';
                        html += '<td class="px-4 py-2 text-sm">' + (s.storage_location || '-') + '</td>';
                        html += '</tr>';
                    });
                    html += '</tbody></table></div>';
                } else if (data.summary || data.forecast || data.recommendations) {
                    html = '<div class="space-y-4">';
                    if (data.summary) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Сводка</h4><p class="text-sm whitespace-pre-wrap">' + data.summary + '</p></div>';
                    if (data.forecast) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Прогноз</h4><p class="text-sm whitespace-pre-wrap">' + data.forecast + '</p></div>';
                    if (data.recommendations) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Рекомендации</h4><p class="text-sm whitespace-pre-wrap">' + data.recommendations + '</p></div>';
                    html += '</div>';
                } else {
                    html = '<pre class="text-sm bg-dark-700 p-4 rounded-lg overflow-x-auto">' + JSON.stringify(data, null, 2) + '</pre>';
                }
                
                document.getElementById('report-content').innerHTML = html;
            } catch (error) {
                alert('Ошибка генерации отчёта: ' + error.message);
            }
        }"""

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('/app/static/index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed!')
else:
    print('Old code not found, trying alternative...')
    # Try alternative with just the display line
    old_display = "document.getElementById('report-content').textContent = content.content || JSON.stringify(content, null, 2);"
    new_display = """let data = content;
                    if (data.content) {
                        document.getElementById('report-content').innerHTML = '<div class="whitespace-pre-wrap">' + data.content + '</div>';
                    } else if (data.samples && Array.isArray(data.samples)) {
                        let html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700"><thead class="bg-dark-700"><tr>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Статус</th>';
                        html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Локация</th></tr></thead><tbody class="bg-dark-800 divide-y divide-dark-700">';
                        data.samples.forEach(s => {
                            html += '<tr><td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';
                            html += '<td class="px-4 py-2 text-sm">' + (s.name || '-') + '</td>';
                            html += '<td class="px-4 py-2 text-sm">' + (s.sample_number || '-') + '</td>';
                            html += '<td class="px-4 py-2 text-sm">' + (s.current_quantity || 0) + ' ' + (s.unit || '') + '</td>';
                            html += '<td class="px-4 py-2 text-sm"><span class="px-2 py-1 text-xs rounded-full ' + 
                                (s.status === 'expired' ? 'bg-red-600/20 text-red-400' : 'bg-green-600/20 text-green-400') + '">' + (s.status || '-') + '</span></td>';
                            html += '<td class="px-4 py-2 text-sm">' + (s.storage_location || '-') + '</td></tr>';
                        });
                        html += '</tbody></table></div>';
                        document.getElementById('report-content').innerHTML = html;
                    } else {
                        document.getElementById('report-content').textContent = JSON.stringify(data, null, 2);
                    }"""
    if old_display in content:
        content = content.replace(old_display, new_display)
        with open('/app/static/index.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print('Fixed with alternative!')
    else:
        print('Still not found!')
'''

with open('/tmp/fix_report.py', 'w', encoding='utf-8') as f:
    f.write(script)

subprocess.run(['docker', 'cp', '/tmp/fix_report.py', 'samplika_api:/tmp/fix_report.py'], check=True)
result = subprocess.run(['docker', 'exec', 'samplika_api', 'python3', '/tmp/fix_report.py'], 
                      capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
