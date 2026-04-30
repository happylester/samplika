with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add summary alias for inventory_summary
content = content.replace(
    'if report.report_type == "inventory_summary":',
    'if report.report_type in ("inventory_summary", "summary"):'
)

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Added summary alias')
