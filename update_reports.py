with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the entire reports section with new version
old_section = '''<div class="card p-6">
            <h2 class="text-2xl font-bold mb-4">Генерация отчётов</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4" id="reports-list">
                
                <div class="card p-6 hover:bg-dark-700 transition-colors cursor-pointer" onclick="generateReport('inventory_summary')">
                    <div class="flex items-center space-x-4">
                        <div class="bg-blue-600/20 p-3 rounded-lg">
                            <i class="fas fa-boxes text-blue-500 text-2xl"></i>
                        </div>
                        <div>
                            <h3 class="font-bold">Сводка по остаткам</h3>
                            <p class="text-gray-400 text-sm">Текущие остатки по всем сериям</p>
                        </div>
                    </div>
                </div>
                
                <div class="card p-6 hover:bg-dark-700 transition-colors cursor-pointer" onclick="generateReport('expiration_report')">
                    <div class="flex items-center space-x-4">
                        <div class="bg-red-600/20 p-3 rounded-lg">
                            <i class="fas fa-exclamation-triangle text-red-500 text-2xl"></i>
                        </div>
                        <div>
                            <h3 class="font-bold">Истечение срока</h3>
                            <p class="text-gray-400 text-sm">Образцы, истекающие в ближайшие 6 месяцев</p>
                        </div>
                    </div>
                </div>
                
                <div class="card p-6 hover:bg-dark-700 transition-colors cursor-pointer" onclick="generateReport('withdrawal_history')">
                    <div class="flex items-center space-x-4">
                        <div class="bg-green-600/20 p-3 rounded-lg">
                            <i class="fas fa-history text-green-500 text-2xl"></i>
                        </div>
                        <div>
                            <h3 class="font-bold">История отборов</h3>
                            <p class="text-gray-400 text-sm">История всех отборов проб</p>
                        </div>
                    </div>
                </div>
                
                <div class="card p-6 hover:bg-dark-700 transition-colors cursor-pointer" onclick="generateReport('audit_trail')">
                    <div class="flex items-center space-x-4">
                        <div class="bg-purple-600/20 p-3 rounded-lg">
                            <i class="fas fa-clipboard-list text-purple-500 text-2xl"></i>
                        </div>
                        <div>
                            <h3 class="font-bold">Аудитная трасса</h3>
                            <p class="text-gray-400 text-sm">История всех изменений</p>
                        </div>
                    </div>
                </div>
                
                <div class="card p-6 hover:bg-dark-700 transition-colors cursor-pointer" onclick="generateReport('consumption_forecast')">
                    <div class="flex items-center space-x-4">
                        <div class="bg-yellow-600/20 p-3 rounded-lg">
                            <i class="fas fa-chart-line text-yellow-500 text-2xl"></i>
                        </div>
                        <div>
                            <h3 class="font-bold">Прогноз расходов</h3>
                            <p class="text-gray-400 text-sm">Прогноз исчерпания образцов</p>
                        </div>
                    </div>
                </div>
                
            </div>'''

new_section = '''<div class="card p-6">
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
        </div>'''

if old_section in content:
    content = content.replace(old_section, new_section)
    with open('/app/static/index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Updated reports section with PDF buttons')
else:
    print('Old section not found')
