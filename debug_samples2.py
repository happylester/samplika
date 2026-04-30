import subprocess

# Read current file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix loadSamples to check if tbody exists
old_samples = '''async function loadSamples() {
            console.log('loadSamples called');
            try {
                const samples = await fetch(`${API_URL}/samples/`).then(r => r.json());
                const tbody = document.getElementById('samples-table');
                tbody.innerHTML = samples.map(s => `'''

new_samples = '''async function loadSamples() {
            console.log('loadSamples called');
            try {
                const samples = await fetch(`${API_URL}/samples/`).then(r => r.json());
                console.log('Samples data:', samples);
                const tbody = document.getElementById('samples-table');
                console.log('Tbody:', tbody);
                if (!tbody) {
                    console.error('samples-table not found!');
                    return;
                }
                tbody.innerHTML = samples.map(s => `'''

if old_samples in content:
    content = content.replace(old_samples, new_samples)
    
    with open('/tmp/index_fix_samples2.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_fix_samples2.html', 'samplika_api:/app/static/index.html'])
    print('Added debug logging to loadSamples')
else:
    print('Pattern not found')
