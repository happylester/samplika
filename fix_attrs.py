with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix all occurrences of s.name, s.registry_number, s.expiration_date
content = content.replace('"name": s.name,', '"name": s.series.product.name,')
content = content.replace('"registry_number": s.registry_number,', '"registry_number": s.series.registry_number,')
content = content.replace('s.expiration_date.strftime', 's.series.expiration_date.strftime')
content = content.replace('(s.expiration_date - now).days', '(s.series.expiration_date - now).days')

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed all Sample attribute errors')
