import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add proper handling for withdrawals in headers
old_headers = '''} else if (reportData.forecasts) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Расход/мес</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Прогноз исчерпания</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Уверенность</th>';
                        } else {'''

new_headers = '''} else if (reportData.forecasts) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Расход/мес</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Прогноз исчерпания</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Уверенность</th>';
                        } else if (reportData.withdrawals) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Дата</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Количество</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Цель</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Тип анализа</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Лаборатория</th>';
                        } else {'''

if old_headers in content:
    content = content.replace(old_headers, new_headers)
    
    # Add withdrawals cells in forEach
    old_else2 = '''} else {
                                html += '<td class="px-4 py-2 text-sm" style="display: table-cell;">' + (s.registry_number || '-') + '</td>';'''
    
    new_else2 = '''} else if (reportData.withdrawals) {
                                html += '<td class="px-4 py-2 text-sm">' + (s.date || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.sample || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.series || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.quantity || 0) + ' шт</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.purpose || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.analysis_type || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.lab || '-') + '</td>';
                            } else {
                                html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';'''
    
    if old_else2 in content:
        content = content.replace(old_else2, new_else2)
    
    with open('/tmp/index_withdrawals.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_withdrawals.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added proper withdrawals handling")
else:
    print("Pattern not found")
