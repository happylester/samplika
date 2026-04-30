with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the generateReport function
old_func = '''function generateReport(type) {
            fetch(API_URL + '/withdrawals/reports', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ report_type: type })
            })
            .then(r => r.json())
            .then(report => {
                return fetch(API_URL + '/withdrawals/reports/' + report.id).then(r => r.json());
            })
            .then(reportData => {
                document.getElementById('report-result').classList.remove('hidden');
                let html = '';
                if (reportData.summary) {
                    html += '<div class="mb-4"><strong class="text-gray-200">Сводка:</strong><pre class="bg-gray-900 p-3 rounded whitespace-pre-line text-gray-300">' + reportData.summary + '</pre></div>';
                }
                if (reportData.content) {
                    try {
                        const contentObj = typeof reportData.content === 'string' ? JSON.parse(reportData.content) : reportData.content;
                        html += '<pre class="bg-gray-900 p-3 rounded text-xs overflow-auto max-h-96 text-gray-300">' + JSON.stringify(contentObj, null, 2) + '</pre>';
                    } catch (e) {
                        html += '<pre class="bg-gray-900 p-3 rounded text-xs text-gray-300">' + reportData.content + '</pre>';
                    }
                }
                document.getElementById('report-content').innerHTML = html;
            })
            .catch(e => alert('Ошибка: ' + e.message));
        }'''

new_func = '''function generateReport(type) {
            fetch(API_URL + '/withdrawals/reports', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ report_type: type })
            })
            .then(r => r.json())
            .then(report => {
                return fetch(API_URL + '/withdrawals/reports/' + report.id).then(r => r.json());
            })
            .then(reportData => {
                document.getElementById('report-result').classList.remove('hidden');
                let html = '';
                
                // Show summary
                if (reportData.summary) {
                    html += '<div class="mb-6"><h4 class="text-lg font-semibold text-blue-400 mb-3"><i class="fas fa-info-circle mr-2"></i>Сводка</h4><div class="bg-gray-900 p-4 rounded whitespace-pre-line text-gray-300 border border-gray-700">' + reportData.summary + '</div></div>';
                }
                
                // Show content based on type
                if (reportData.content) {
                    try {
                        const contentObj = typeof reportData.content === 'string' ? JSON.parse(reportData.content) : reportData.content;
                        
                        // Format based on report type
                        if (contentObj.forecasts) {
                            // Consumption forecast - show as table
                            html += '<h4 class="text-lg font-semibold text-yellow-400 mb-3"><i class="fas fa-chart-line mr-2"></i>Прогноз расхода</h4>';
                            html += '<div class="overflow-x-auto"><table class="w-full text-sm"><thead class="bg-gray-800"><tr><th class="p-3 text-left">Образец</th><th class="p-3 text-left">Серия</th><th class="p-3 text-left">Остаток</th><th class="p-3 text-left">Расход/мес</th><th class="p-3 text-left">Истечение</th><th class="p-3 text-left">Уверенность</th></tr></thead><tbody>';
                            contentObj.forecasts.forEach(f => {
                                html += '<tr class="border-b border-gray-700"><td class="p-3">' + f.sample + '</td><td class="p-3">' + f.series + '</td><td class="p-3">' + f.current_quantity + '</td><td class="p-3">' + f.avg_monthly_consumption.toFixed(2) + '</td><td class="p-3">' + f.projected_depletion + '</td><td class="p-3">' + (f.confidence * 100) + '%</td></tr>';
                            });
                            html += '</tbody></table></div>';
                            if (contentObj.at_risk_count) {
                                html += '<p class="mt-4 text-yellow-400"><i class="fas fa-exclamation-triangle mr-2"></i>Критических образцов: ' + contentObj.at_risk_count + '</p>';
                            }
                        } else if (contentObj.samples) {
                            // Inventory summary - show as table
                            html += '<h4 class="text-lg font-semibold text-blue-400 mb-3"><i class="fas fa-boxes mr-2"></i>Остатки по образцам</h4>';
                            html += '<div class="overflow-x-auto"><table class="w-full text-sm"><thead class="bg-gray-800"><tr><th class="p-3 text-left">Рег. номер</th><th class="p-3 text-left">Название</th><th class="p-3 text-left">Образец</th><th class="p-3 text-left">Остаток</th><th class="p-3 text-left">Статус</th><th class="p-3 text-left">Место</th></tr></thead><tbody>';
                            contentObj.samples.forEach(s => {
                                html += '<tr class="border-b border-gray-700"><td class="p-3">' + s.registry_number + '</td><td class="p-3">' + s.name + '</td><td class="p-3">' + s.sample_number + '</td><td class="p-3">' + s.current_quantity + ' ' + s.unit + '</td><td class="p-3"><span class="px-2 py-1 rounded text-xs">' + s.status + '</span></td><td class="p-3">' + s.storage_location + '</td></tr>';
                            });
                            html += '</tbody></table></div>';
                        } else if (contentObj.expiring_samples) {
                            // Expiration report - show as table
                            html += '<h4 class="text-lg font-semibold text-red-400 mb-3"><i class="fas fa-exclamation-triangle mr-2"></i>Истекающие серии</h4>';
                            html += '<div class="overflow-x-auto"><table class="w-full text-sm"><thead class="bg-gray-800"><tr><th class="p-3 text-left">Рег. номер</th><th class="p-3 text-left">Партия</th><th class="p-3 text-left">Продукт</th><th class="p-3 text-left">Образец</th><th class="p-3 text-left">Истекает</th><th class="p-3 text-left">Дней</th></tr></thead><tbody>';
                            contentObj.expiring_samples.forEach(s => {
                                html += '<tr class="border-b border-gray-700"><td class="p-3">' + s.registry_number + '</td><td class="p-3">' + s.series + '</td><td class="p-3">' + s.product + '</td><td class="p-3">' + s.sample_number + '</td><td class="p-3 text-red-400">' + s.expiration_date + '</td><td class="p-3">' + s.days_remaining + '</td></tr>';
                            });
                            html += '</tbody></table></div>';
                        } else if (contentObj.withdrawals) {
                            // Withdrawal history - show as table
                            html += '<h4 class="text-lg font-semibold text-green-400 mb-3"><i class="fas fa-history mr-2"></i>История отборов</h4>';
                            html += '<div class="overflow-x-auto"><table class="w-full text-sm"><thead class="bg-gray-800"><tr><th class="p-3 text-left">Дата</th><th class="p-3 text-left">Образец</th><th class="p-3 text-left">Партия</th><th class="p-3 text-left">Кол-во</th><th class="p-3 text-left">Цель</th><th class="p-3 text-left">Лаборатория</th></tr></thead><tbody>';
                            contentObj.withdrawals.forEach(w => {
                                html += '<tr class="border-b border-gray-700"><td class="p-3">' + w.date + '</td><td class="p-3">' + w.sample + '</td><td class="p-3">' + w.series + '</td><td class="p-3">' + w.quantity + '</td><td class="p-3">' + w.purpose + '</td><td class="p-3">' + w.lab + '</td></tr>';
                            });
                            html += '</tbody></table></div>';
                            if (contentObj.by_purpose) {
                                html += '<h5 class="text-md font-semibold mt-4 mb-2">По целям:</h5><div class="flex flex-wrap gap-2">';
                                for (const [purpose, count] of Object.entries(contentObj.by_purpose)) {
                                    html += '<span class="bg-gray-800 px-3 py-1 rounded text-sm">' + purpose + ': ' + count + '</span>';
                                }
                                html += '</div>';
                            }
                        } else {
                            // Fallback - show as JSON
                            html += '<pre class="bg-gray-900 p-3 rounded text-xs overflow-auto max-h-96 text-gray-300">' + JSON.stringify(contentObj, null, 2) + '</pre>';
                        }
                    } catch (e) {
                        html += '<pre class="bg-gray-900 p-3 rounded text-xs text-gray-300">' + String(reportData.content) + '</pre>';
                    }
                }
                
                document.getElementById('report-content').innerHTML = html;
            })
            .catch(e => alert('Ошибка: ' + e.message));
        }'''

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('/app/static/index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Fixed report display with tables')
else:
    print('Function not found')
