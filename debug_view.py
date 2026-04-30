import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add debug logging
old_func = """function showView(view) {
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

new_func = """function showView(view) {
            console.log('showView called with:', view);
            console.log('Looking for element:', `${view}-view`);
            document.querySelectorAll('.view').forEach(v => {
                if (v) v.classList.add('hidden');
            });
            const viewEl = document.getElementById(`${view}-view`);
            console.log('Found element:', viewEl);
            if (viewEl) {
                viewEl.classList.remove('hidden');
                loadView(view);
            } else {
                console.error('View not found:', view);
                // Try to list all available elements
                console.log('Available views:', document.querySelectorAll('[id$="-view"]'));
            }
        }"""

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('/tmp/index_debug_view.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_debug_view.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added debug logging to showView")
else:
    print("Pattern not found")
