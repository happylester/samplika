with open('/app/app/main_clean.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Update cache headers
old = '''response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"'''

new = '''response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0, private"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        response.headers["X-Cache-Buster"] = str(int(__import__('time').time()))'''

if old in content:
    content = content.replace(old, new)
    with open('/app/app/main_clean.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Updated cache headers')
else:
    print('Not found')
