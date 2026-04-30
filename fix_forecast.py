import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add forecasts to the items check
old = 'let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || (reportData.audit_trail && reportData.audit_trail.changes);'
new = 'let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || (reportData.audit_trail && reportData.audit_trail.changes) || reportData.forecasts;'

if old in content:
    content = content.replace(old, new)
    
    # Add headers for forecasts
    old_headers = '''if (reportData.expiring_samples) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Срок хранения</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Дней осталось</th>';
                        } else {'''
    
    new_headers = '''if (reportData.expiring_samples) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Срок хранения</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Дней осталось</th>';
                        } else if (reportData.forecasts) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Расход/мес</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Прогноз исчерпания</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Уверенность</th>';
                        } else {'''
    
    if old_headers in content:
        content = content.replace(old_headers, new_headers)
        
        # Add forecast cells in the forEach
        old_else = '''} else {
                                html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';'''
        
        new_else = '''} else if (reportData.forecasts) {
                                html += '<td class="px-4 py-2 text-sm">' + (s.sample || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.series || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.current_quantity || 0) + ' шт</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.avg_monthly_consumption || 0) + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.projected_depletion || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm"><span class="px-2 py-1 text-xs rounded-full ' +
                                    (s.confidence >= 0.8 ? 'bg-green-600/20 text-green-400' :
                                     s.confidence >= 0.6 ? 'bg-orange-600/20 text-orange-400' :
                                     'bg-red-600/20 text-red-400') + '">' + Math.round((s.confidence || 0) * 100) + '%</span></td>';
                            } else {
                                html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';'''
        
        if old_else in content:
            content = content.replace(old_else, new_else)
    
    with open('/tmp/index_forecast.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_forecast.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added forecasts handling with proper columns")
else:
    print("Pattern not found")
