import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add forecasts handling before the final else
old_else = '''} else if (reportData.withdrawals) {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.date || '-') + '</td>';'''

new_else = '''} else if (reportData.forecasts) {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.sample || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.series || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.current_quantity || 0) + ' шт</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.avg_monthly_consumption || 0) + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.projected_depletion || '-') + '</td>';
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap"><span class="px-2 py-1 text-xs rounded-full ' +
                                    (s.confidence >= 0.8 ? 'bg-green-600/20 text-green-400' :
                                     s.confidence >= 0.6 ? 'bg-orange-600/20 text-orange-400' :
                                     'bg-red-600/20 text-red-400') + '">' + Math.round((s.confidence || 0) * 100) + '%</span></td>';
                            } else if (reportData.withdrawals) {
                                html += '<td class="px-4 py-2 text-sm whitespace-nowrap">' + (s.date || '-') + '</td>';'''

if old_else in content:
    content = content.replace(old_else, new_else)
    
    with open('/tmp/index_forecast2.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_forecast2.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added forecasts cell generation")
else:
    print("Pattern not found")
