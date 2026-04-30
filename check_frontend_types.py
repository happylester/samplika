with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()
    
# Find all generateReport calls
import re
matches = re.findall(r"generateReport\('([^']+)'\)", content)
print('Report types in frontend:')
for m in set(matches):
    print(' ', m)
