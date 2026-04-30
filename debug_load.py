import subprocess

# Read current file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add debug logging to loadView
old_loadview = '''async function loadView(view) {
            try {
                switch(view) {'''

new_loadview = '''async function loadView(view) {
            console.log('loadView called:', view);
            try {
                switch(view) {'''

if old_loadview in content:
    content = content.replace(old_loadview, new_loadview)
    
    # Also add logging to loadSeries and loadSamples
    old_loadseries = '''async function loadSeries() {
            try {'''
    new_loadseries = '''async function loadSeries() {
            console.log('loadSeries called');
            try {'''
    content = content.replace(old_loadseries, new_loadseries)
    
    old_loadsamples = '''async function loadSamples() {
            try {'''
    new_loadsamples = '''async function loadSamples() {
            console.log('loadSamples called');
            try {'''
    content = content.replace(old_loadsamples, new_loadsamples)
    
    with open('/tmp/index_debug_load.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_debug_load.html', 'samplika_api:/app/static/index.html'])
    print('Added debug logging to loadView, loadSeries, loadSamples')
else:
    print('Pattern not found')
