import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Replace the data parsing to handle JSON string in content field
old_code = """const data = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                console.log('Report data received:', data);
                console.log('Has samples?', data.samples, Array.isArray(data.samples));
                
                document.getElementById('report-result').classList.remove('hidden');
                
                // Format the report content
                let html = '';
                if (data.content) {"""

new_code = """const data = await fetch(`${API_URL}/withdrawals/reports/${report.id}`).then(r => r.json());
                console.log('Report data received:', data);
                
                document.getElementById('report-result').classList.remove('hidden');
                
                // Parse content if it's a JSON string
                let reportData = data;
                if (data.content && typeof data.content === 'string') {
                    try {
                        reportData = JSON.parse(data.content);
                        console.log('Parsed content:', reportData);
                    } catch(e) {
                        console.log('Content is not JSON, using as-is');
                    }
                }
                
                // Format the report content
                let html = '';
                if (reportData.samples && Array.isArray(reportData.samples)) {"""

if old_code in content:
    content = content.replace(old_code, new_code)
    
    # Also need to replace all remaining data. with reportData. in the table generation
    replacements = [
        ('data.samples.forEach', 'reportData.samples.forEach'),
        ("data.summary || data.forecast || data.recommendations", "reportData.summary || reportData.forecast || reportData.recommendations"),
        ('if (data.summary)', 'if (reportData.summary)'),
        ('if (data.forecast)', 'if (reportData.forecast)'),
        ('if (data.recommendations)', 'if (reportData.recommendations)'),
        ("JSON.stringify(data, null, 2)", "JSON.stringify(reportData, null, 2)"),
    ]
    for old, new in replacements:
        if old in content:
            content = content.replace(old, new)
            print(f"Replaced: {old}")
    
    with open('/tmp/index_parsed.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_parsed.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Done! Now parsing JSON from content field")
else:
    print("Code not found exactly")
    # Show what we have around that area
    if "console.log('Report data received'" in content:
        print("Found console.log line")
