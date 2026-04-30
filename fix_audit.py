import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Find where we check for items and add handling for empty changes
old_check = '''let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || reportData.audit_trail;
                    
                    if (items && Array.isArray(items) && items.length > 0) {'''

new_check = '''let items = reportData.samples || reportData.expiring_samples || reportData.withdrawals || (reportData.audit_trail && reportData.audit_trail.changes);
                    
                    // Handle audit trail with period info
                    if (reportData.period && !items) {
                        html = '<div class="p-4 bg-dark-700 rounded-lg"><h4 class="font-bold mb-2">Период</h4>';
                        html += '<p class="text-sm">От: ' + (reportData.period.start || '-') + '</p>';
                        html += '<p class="text-sm">До: ' + (reportData.period.end || '-') + '</p>';
                        if (reportData.summary) {
                            html += '<div class="mt-4 p-3 bg-dark-800 rounded"><p class="text-sm whitespace-pre-wrap">' + reportData.summary + '</p></div>';
                        }
                        html += '</div>';
                        document.getElementById('report-content').innerHTML = html;
                        return; // Exit early for audit trail with no changes
                    }
                    
                    if (items && Array.isArray(items) && items.length > 0) {'''

if old_check in content:
    content = content.replace(old_check, new_check)
    
    with open('/tmp/index_audit.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_audit.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added audit trail period handling")
else:
    print("Pattern not found, trying alternative...")
    # Try simpler fix - just show period info
    if 'let items = reportData.samples' in content:
        print("Found items line - checking context")
