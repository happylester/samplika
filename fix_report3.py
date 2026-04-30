import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace the entire generateReport function with a simpler, working version
old_func = """async function generateReport(type) {
            try {
                const report = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                }).then(r => r.json());

                const content = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                
                document.getElementById('report-result').classList.remove('hidden');
                
                // Format the report content
                let html = '';
                if (content.content) {
                    html = '<div class="whitespace-pre-wrap">' + data.content + '</div>';
                } else if (content.samples && Array.isArray(content.samples)) {
                    html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700">';
                    html += '<thead class="bg-dark-700"><tr>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Статус</th>';
                    html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Локация</th>';
                    html += '</tr></thead><tbody class="bg-dark-800 divide-y divide-dark-700">';
                    content.samples.forEach(s => {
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
                } else if (content.summary || content.forecast || content.recommendations) {
                    html = '<div class="space-y-4">';
                    if (content.summary) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Сводка</h4><p class="text-sm whitespace-pre-wrap">' + data.summary + '</p></div>';
                    if (content.forecast) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Прогноз</h4><p class="text-sm whitespace-pre-wrap">' + data.forecast + '</p></div>';
                    if (content.recommendations) html += '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Рекомендации</h4><p class="text-sm whitespace-pre-wrap">' + data.recommendations + '</p></div>';
                    html += '</div>';
                } else {
                    html = '<pre class="text-sm bg-dark-700 p-4 rounded-lg overflow-x-auto">' + JSON.stringify(data, null, 2) + '</pre>';
                }
                
                document.getElementById('report-content').innerHTML = html;
            } catch (error) {
                alert('Ошибка генерации отчёта: ' + error.message);
            }
        }"""

new_func = """async function generateReport(type) {
            try {
                console.log('Generating report:', type);
                
                // Create report
                const reportResp = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                });
                const report = await reportResp.json();
                console.log('Report created:', report);
                
                // Get report content
                const contentResp = await fetch(`${API_URL}/withdrawals/reports/${report.id}`);
                const reportData = await contentResp.json();
                console.log('Report data:', reportData);
                
                document.getElementById('report-result').classList.remove('hidden');
                
                // Build table if we have samples
                if (reportData.samples && Array.isArray(reportData.samples) && reportData.samples.length > 0) {
                    let table = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-600 border border-dark-600">';
                    table += '<thead class="bg-dark-700"><tr>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">Рег. номер</th>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">Продукт</th>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">№ образца</th>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">Остаток</th>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">Статус</th>';
                    table += '<th class="px-4 py-3 text-left text-xs font-bold text-white uppercase tracking-wider">Локация</th>';
                    table += '</tr></thead>';
                    table += '<tbody class="bg-dark-800 divide-y divide-dark-600">';
                    
                    reportData.samples.forEach(s => {
                        let statusColor = 'bg-green-600/20 text-green-400';
                        if (s.status === 'expired') statusColor = 'bg-red-600/20 text-red-400';
                        else if (s.status === 'DEPLETED') statusColor = 'bg-orange-600/20 text-orange-400';
                        
                        table += '<tr class="hover:bg-dark-700">';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap">' + (s.registry_number || '-') + '</td>';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap">' + (s.name || '-') + '</td>';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap">' + (s.sample_number || '-') + '</td>';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap">' + (s.current_quantity || 0) + ' ' + (s.unit || '') + '</td>';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap"><span class="px-2 py-1 text-xs rounded-full font-medium ' + statusColor + '">' + (s.status || '-') + '</span></td>';
                        table += '<td class="px-4 py-3 text-sm whitespace-nowrap">' + (s.storage_location || '-') + '</td>';
                        table += '</tr>';
                    });
                    
                    table += '</tbody></table></div>';
                    document.getElementById('report-content').innerHTML = table;
                } else if (reportData.content) {
                    document.getElementById('report-content').innerHTML = '<div class="whitespace-pre-wrap p-4 bg-dark-700 rounded-lg">' + reportData.content + '</div>';
                } else {
                    document.getElementById('report-content').innerHTML = '<pre class="text-xs bg-dark-700 p-4 rounded">' + JSON.stringify(reportData, null, 2) + '</pre>';
                }
            } catch (error) {
                console.error('Report error:', error);
                alert('Ошибка генерации отчёта: ' + error.message);
            }
        }"""

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('/tmp/index_fixed3.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_fixed3.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Replaced generateReport function with working version!")
else:
    print("Old function not found exactly. Trying to find generateReport...")
    if "async function generateReport" in content:
        print("Found generateReport function")
    else:
        print("generateReport function not found!")
