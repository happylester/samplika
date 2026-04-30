import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Find the start of the samples check
start_marker = "if (reportData.samples && Array.isArray(reportData.samples)) {"
end_marker = "html += '</tbody></table></div>';"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker, start_idx)

if start_idx == -1 or end_idx == -1:
    print("Could not find markers")
    exit(1)

# New code to insert
new_code = '''// Determine which array to use
                    let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || reportData.audit_trail;
                    
                    if (items && Array.isArray(items) && items.length > 0) {
                        html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700">';
                        html += '<thead class="bg-dark-700"><tr>';
                        
                        // Dynamic headers based on data
                        if (reportData.expiring_samples) {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Серия</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Срок хранения</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Дней осталось</th>';
                        } else {
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Рег. номер</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Продукт</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">№ образца</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Остаток</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Статус</th>';
                            html += '<th class="px-4 py-2 text-left text-xs font-medium text-gray-300 uppercase">Локация</th>';
                        }
                        
                        html += '</tr></thead><tbody class="bg-dark-800 divide-y divide-dark-700">';
                        
                        items.forEach(s => {
                            html += '<tr>';
                            if (reportData.expiring_samples) {
                                html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.series || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.product || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.sample_number || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.expiration_date || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.current_quantity || 0) + ' ' + (s.unit || 'шт') + '</td>';
                                html += '<td class="px-4 py-2 text-sm"><span class="px-2 py-1 text-xs rounded-full ' +
                                    (s.days_remaining < 30 ? 'bg-red-600/20 text-red-400' :
                                     s.days_remaining < 90 ? 'bg-orange-600/20 text-orange-400' :
                                     'bg-green-600/20 text-green-400') + '>' + (s.days_remaining || '-') + ' дн.</span></td>';
                            } else {
                                html += '<td class="px-4 py-2 text-sm">' + (s.registry_number || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.name || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.sample_number || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.current_quantity || 0) + ' ' + (s.unit || '') + '</td>';
                                html += '<td class="px-4 py-2 text-sm"><span class="px-2 py-1 text-xs rounded-full ' +
                                    (s.status === 'expired' ? 'bg-red-600/20 text-red-400' :
                                     s.status === 'DEPLETED' ? 'bg-orange-600/20 text-orange-400' :
                                     'bg-green-600/20 text-green-400') + '>' + (s.status || '-') + '</span></td>';
                                html += '<td class="px-4 py-2 text-sm">' + (s.storage_location || '-') + '</td>';
                            }
                            html += '</tr>';
                        });
                        
                        html += '</tbody></table></div>';'''

# Replace the old code with new code
new_content = content[:start_idx] + new_code + content[end_idx + len(end_marker):]

# Write back
with open('/tmp/index_updated.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

subprocess.run(['docker', 'cp', '/tmp/index_updated.html', 'samplika_api:/app/static/index.html'], check=True)
print("Fixed! Now handles expiring_samples with dynamic headers")
