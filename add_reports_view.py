with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    content = f.read()

# Add reports view before closing body tag
reports_view = '''
        <!-- Reports View -->
        <div id="view-reports" class="view hidden">
            <div class="card p-6">
                <h2 class="text-2xl font-bold mb-4">Генерация отчётов</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4" id="reports-list">
                    
                    <div class="card p-6 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between mb-3">
                            <div class="flex items-center space-x-3">
                                <div class="bg-blue-600/20 p-2 rounded-lg">
                                    <i class="fas fa-boxes text-blue-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Сводка по остаткам</h3>
                                    <p class="text-gray-400 text-xs">Текущие остатки</p>
                                </div>
                            </div>
                            <button onclick="generateAndDownloadPDF('inventory_summary')" class="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded-lg text-xs flex items-center space-x-1 transition-colors">
                                <i class="fas fa-file-pdf"></i>
                                <span>PDF</span>
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-6 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between mb-3">
                            <div class="flex items-center space-x-3">
                                <div class="bg-red-600/20 p-2 rounded-lg">
                                    <i class="fas fa-exclamation-triangle text-red-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Истечение срока</h3>
                                    <p class="text-gray-400 text-xs">Истекающие образцы</p>
                                </div>
                            </div>
                            <button onclick="generateAndDownloadPDF('expiration_report')" class="bg-red-600 hover:bg-red-700 text-white px-3 py-1.5 rounded-lg text-xs flex items-center space-x-1 transition-colors">
                                <i class="fas fa-file-pdf"></i>
                                <span>PDF</span>
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-6 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between mb-3">
                            <div class="flex items-center space-x-3">
                                <div class="bg-green-600/20 p-2 rounded-lg">
                                    <i class="fas fa-history text-green-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">История отборов</h3>
                                    <p class="text-gray-400 text-xs">История отборов</p>
                                </div>
                            </div>
                            <button onclick="generateAndDownloadPDF('withdrawal_history')" class="bg-green-600 hover:bg-green-700 text-white px-3 py-1.5 rounded-lg text-xs flex items-center space-x-1 transition-colors">
                                <i class="fas fa-file-pdf"></i>
                                <span>PDF</span>
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-6 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between mb-3">
                            <div class="flex items-center space-x-3">
                                <div class="bg-purple-600/20 p-2 rounded-lg">
                                    <i class="fas fa-clipboard-list text-purple-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Аудитная трасса</h3>
                                    <p class="text-gray-400 text-xs">История изменений</p>
                                </div>
                            </div>
                            <button onclick="generateAndDownloadPDF('audit_trail')" class="bg-purple-600 hover:bg-purple-700 text-white px-3 py-1.5 rounded-lg text-xs flex items-center space-x-1 transition-colors">
                                <i class="fas fa-file-pdf"></i>
                                <span>PDF</span>
                            </button>
                        </div>
                    </div>
                    
                    <div class="card p-6 hover:bg-dark-700 transition-colors">
                        <div class="flex items-center justify-between mb-3">
                            <div class="flex items-center space-x-3">
                                <div class="bg-yellow-600/20 p-2 rounded-lg">
                                    <i class="fas fa-chart-line text-yellow-500 text-xl"></i>
                                </div>
                                <div>
                                    <h3 class="font-bold text-sm">Прогноз расходов</h3>
                                    <p class="text-gray-400 text-xs">Прогноз исчерпания</p>
                                </div>
                            </div>
                            <button onclick="generateAndDownloadPDF('consumption_forecast')" class="bg-yellow-600 hover:bg-yellow-700 text-white px-3 py-1.5 rounded-lg text-xs flex items-center space-x-1 transition-colors">
                                <i class="fas fa-file-pdf"></i>
                                <span>PDF</span>
                            </button>
                        </div>
                    </div>
                    
                </div>
                
                <!-- Report preview section -->
                <div id="report-result" class="hidden mt-6">
                    <h3 class="text-xl font-bold mb-3">Результат:</h3>
                    <div id="report-content" class="bg-dark-900 p-4 rounded-lg overflow-auto text-sm"></div>
                </div>
            </div>
        </div>
'''

# Insert before </body>
content = content.replace('</body>', reports_view + '\n</body>')

with open('/app/static/index.html', 'w', encoding='utf-16') as f:
    f.write(content)

print('Added reports view with PDF buttons')
