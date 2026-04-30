import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add debug logging before items check
old_items = '''// Determine which array to use
                    let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || (reportData.audit_trail && reportData.audit_trail.changes) || reportData.forecasts;'''

new_items = '''// Determine which array to use
                    console.log('ReportData for items:', reportData);
                    console.log('Has withdrawals?', reportData.withdrawals, Array.isArray(reportData.withdrawals));
                    let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || (reportData.audit_trail && reportData.audit_trail.changes) || reportData.forecasts;
                    console.log('Items found:', items, items ? items.length : 0);'''

if old_items in content:
    content = content.replace(old_items, new_items)
    
    with open('/tmp/index_debug2.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_debug2.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added debug logging")
else:
    print("Pattern not found")
