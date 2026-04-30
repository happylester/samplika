with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    content = f.read()

# Add Reports button after AI button in navigation
old_nav = """<button onclick="showView('ai')" class="btn btn-secondary"><i class="fas fa-robot mr-2"></i>AI Помощник</button>"""
new_nav = """<button onclick="showView('ai')" class="btn btn-secondary"><i class="fas fa-robot mr-2"></i>AI Помощник</button>
                    <button onclick="showView('reports')" class="btn btn-secondary"><i class="fas fa-file-alt mr-2"></i>Отчёты</button>"""

content = content.replace(old_nav, new_nav)

# Add Reports view before closing body tag
reports_view = """
        <!-- Reports View -->
        <div id="view-reports" class="view hidden">
            <div class="card p-6">
                <h2 class="text-2xl font-bold mb-4">Генерация отчётов</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                    
                    <div class="card p-4 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-3">
                                <div class="bg-blue-600/20 p-2 rounded-lg">
                                    <i class="fas fa-boxes text-blue-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Сводка по остаткам</h3>
                                    <p class="text-gray-400 text-xs">Текущие остатки</p>
                                </div>
                            </div>
                            <button onclick="generateReport('summary')" class="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded-lg text-xs transition-colors">
                                Генерировать
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-4 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-3">
                                <div class="bg-red-600/20 p-2 rounded-lg">
                                    <i class="fas fa-exclamation-triangle text-red-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Истечение срока</h3>
                                    <p class="text-gray-400 text-xs">Истекающие образцы</p>
                                </div>
                            </div>
                            <button onclick="generateReport('expiration_report')" class="bg-red-600 hover:bg-red-700 text-white px-3 py-1.5 rounded-lg text-xs transition-colors">
                                Генерировать
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-4 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-3">
                                <div class="bg-green-600/20 p-2 rounded-lg">
                                    <i class="fas fa-history text-green-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">История отборов</h3>
                                    <p class="text-gray-400 text-xs">История отборов</p>
                                </div>
                            </div>
                            <button onclick="generateReport('withdrawal_history')" class="bg-green-600 hover:bg-green-700 text-white px-3 py-1.5 rounded-lg text-xs transition-colors">
                                Генерировать
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-4 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-3">
                                <div class="bg-purple-600/20 p-2 rounded-lg">
                                    <i class="fas fa-clipboard-list text-purple-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Аудитная трасса</h3>
                                    <p class="text-gray-400 text-xs">История изменений</p>
                                </div>
                            </div>
                            <button onclick="generateReport('audit_trail')" class="bg-purple-600 hover:bg-purple-700 text-white px-3 py-1.5 rounded-lg text-xs transition-colors">
                                Генерировать
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-4 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-3">
                                <div class="bg-yellow-600/20 p-2 rounded-lg">
                                    <i class="fas fa-chart-line text-yellow-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Прогноз расходов</h3>
                                    <p class="text-gray-400 text-xs">Прогноз исчерпания</p>
                                </div>
                            </div>
                            <button onclick="generateReport('consumption_forecast')" class="bg-yellow-600 hover:bg-yellow-700 text-white px-3 py-1.5 rounded-lg text-xs transition-colors">
                                Генерировать
                            </button>
                        </div>
                    </div>
                    
                </div>
                
                <!-- Report result -->
                <div id="report-result" class="hidden">
                    <h3 class="text-xl font-bold mb-3">Результат:</h3>
                    <div id="report-content" class="bg-dark-900 p-4 rounded-lg overflow-auto text-sm"></div>
                </div>
            </div>
        </div>
"""

content = content.replace('</body>', reports_view + '\n</body>')

# Add generateReport function before closing script tag
js_function = """
        function generateReport(type) {
            (async () => {
                try {
                    const response = await fetch(`${API_URL}/withdrawals/reports`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ report_type: type })
                    });
                    const report = await response.json();
                    
                    if (!report.id) throw new Error('ID отчёта не получен');
                    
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

content = content.replace('</script>', js_function + '\n    </script>')

with open('/app/static/index.html', 'w', encoding='utf-16') as f:
    f.write(content)

print('Added Reports view and function')
