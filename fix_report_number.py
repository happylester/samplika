import re
with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add import random after import json in generate_report function
old_import = '        from datetime import datetime\n        report_number = f"RPT-{datetime.utcnow().strftime'
new_import = '        from datetime import datetime\n        import random\n        report_number = f"RPT-{datetime.utcnow().strftime'

content = content.replace(old_import, new_import)

# Fix the report_number format to include random suffix
old_format = 'report_number = f"RPT-{datetime.utcnow().strftime(\'%Y%m%d%H%M%S\')}"'
new_format = 'report_number = f"RPT-{datetime.utcnow().strftime(\'%Y%m%d%H%M%S\')}-{random.randint(1000, 9999)}"'

content = content.replace(old_format, new_format)

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed report_number generation')
