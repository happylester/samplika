import subprocess
import sys

# Read current file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')

if result.returncode != 0:
    print(f"Error reading file: {result.stderr}")
    sys.exit(1)

content = result.stdout

# Check if table code already exists
if 'table class="min-w-full' in content or 'Рег. номер' in content:
    print("Table code already exists!")
    sys.exit(0)

# Find the generateReport function and replace it
old_pattern = "document.getElementById('report-content').textContent = content.content"

new_code = """
                // Parse and format report data
                let html = '';
                if (content.samples && Array.isArray(content.samples)) {
                    html = '<div class="overflow-x-auto"><table class="min-w-full divide-y divide-dark-700 text-sm">';
                    html += '<thead class="bg-dark-700"><tr>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">Рег. номер</th>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">Продукт</th>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">№ образца</th>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">Остаток</th>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">Статус</th>' +
                        '<th class="px-4 py-3 text-left font-medium text-gray-300">Локация</th>' +
                        '</tr></thead><tbody class="bg-dark-800 divide-y divide-dark-700">';
                    content.samples.forEach(s => {
                        const statusClass = s.status === 'expired' ? 'bg-red-600/20 text-red-400' : 
                                           s.status === 'DEPLETED' ? 'bg-orange-600/20 text-orange-400' : 
                                           'bg-green-600/20 text-green-400';
                        html += '<tr>' +
                            '<td class="px-4 py-2">' + (s.registry_number || '-') + '</td>' +
                            '<td class="px-4 py-2">' + (s.name || '-') + '</td>' +
                            '<td class="px-4 py-2">' + (s.sample_number || '-') + '</td>' +
                            '<td class="px-4 py-2">' + (s.current_quantity || 0) + ' ' + (s.unit || '') + '</td>' +
                            '<td class="px-4 py-2"><span class="px-2 py-1 rounded text-xs ' + statusClass + '">' + (s.status || '-') + '</span></td>' +
                            '<td class="px-4 py-2">' + (s.storage_location || '-') + '</td>' +
                            '</tr>';
                    });
                    html += '</tbody></table></div>';
                } else if (content.content) {
                    html = '<div class="whitespace-pre-wrap p-4 bg-dark-700 rounded-lg">' + content.content + '</div>';
                } else {
                    html = '<pre class="text-xs bg-dark-700 p-4 rounded-lg overflow-auto max-h-96">' + JSON.stringify(content, null, 2) + '</pre>';
                }
                document.getElementById('report-content').innerHTML = html;
"""

if old_pattern in content:
    content = content.replace(old_pattern, new_code)
    
    # Write to temp file and copy to container
    with open('/tmp/index_updated.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_updated.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Successfully updated index.html with table display!")
else:
    print("Could not find the pattern to replace. Checking current content...")
    # Find what's actually there
    import re
    match = re.search(r"report-content.*?content\.", content)
    if match:
        print(f"Found: {match.group(0)[:200]}")
