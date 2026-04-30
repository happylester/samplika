with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add aliases for report types to match frontend
# summary -> inventory_summary
old = 'if report.report_type == "inventory_summary":'
new = 'if report.report_type in ("inventory_summary", "summary"):'

if old in content:
    content = content.replace(old, new)
    print('Added summary alias')
else:
    print('inventory_summary not found')

# Also ensure all report types have proper aliases
aliases = {
    'expiration_report': 'expiration_report',
    'withdrawal_history': 'withdrawal_history', 
    'audit_trail': 'audit_trail',
    'consumption_forecast': 'consumption_forecast'
}

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Report type aliases updated')
