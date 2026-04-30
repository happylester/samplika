with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    content = f.read()

# Add PDF generation function before closing script tag
pdf_function = '''
        async function generateAndDownloadPDF(type) {
            try {
                const response = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                });
                const report = await response.json();
                
                if (!report.id) {
                    throw new Error('ID отчёта не получен');
                }
                
                // Download PDF
                const pdfUrl = `${API_URL}/withdrawals/reports/${report.id}/pdf`;
                window.open(pdfUrl, '_blank');
                
                // Also show preview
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
                alert('Ошибка генерации PDF: ' + error.message);
            }
        }
'''

# Insert before </script>
content = content.replace('</script>', pdf_function + '\n    </script>')

with open('/app/static/index.html', 'w', encoding='utf-16') as f:
    f.write(content)

print('Added PDF function')
