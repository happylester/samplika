with open('/app/static/index.html', 'r', encoding='utf-16') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if '</script>' in line:
        pdf_func = '''        async function generateAndDownloadPDF(type) {
            try {
                const response = await fetch(`${API_URL}/withdrawals/reports`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ report_type: type })
                });
                const report = await response.json();
                if (!report.id) throw new Error('ID отчёта не получен');
                window.open(`${API_URL}/withdrawals/reports/${report.id}/pdf`, '_blank');
            } catch (error) {
                alert('Ошибка PDF: ' + error.message);
            }
        }
'''
        lines.insert(i, pdf_func)
        break

with open('/app/static/index.html', 'w', encoding='utf-16') as f:
    f.writelines(lines)

print('Done')
