import subprocess

# Read current file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace showView with simpler version
old_showview = '''function showView(view) {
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
        }'''

new_showview = '''function showView(view) {
            // Hide all views
            var allViews = document.querySelectorAll('.view');
            for (var i = 0; i < allViews.length; i++) {
                allViews[i].classList.add('hidden');
            }
            // Show selected view
            var selectedView = document.getElementById(view + '-view');
            if (selectedView) {
                selectedView.classList.remove('hidden');
                if (typeof loadView === 'function') {
                    loadView(view);
                }
            }
        }'''

if old_showview in content:
    content = content.replace(old_showview, new_showview)
    
    with open('/tmp/index_simple_showview.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_simple_showview.html', 'samplika_api:/app/static/index.html'])
    print('Replaced showView with simpler version')
else:
    print('Pattern not found')
