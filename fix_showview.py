import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix showView to handle null elements
old_func = """function showView(view) {
            document.querySelectorAll('.view').forEach(v => v.classList.add('hidden'));
            document.getElementById(`${view}-view`).classList.remove('hidden');
            loadView(view);
        }"""

new_func = """function showView(view) {
            document.querySelectorAll('.view').forEach(v => {
                if (v) v.classList.add('hidden');
            });
            const viewEl = document.getElementById(`${view}-view`);
            if (viewEl) {
                viewEl.classList.remove('hidden');
                loadView(view);
            } else {
                console.error('View not found:', view);
            }
        }"""

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('/tmp/index_fix_view.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_fix_view.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed showView to handle null elements")
else:
    print("Pattern not found")
