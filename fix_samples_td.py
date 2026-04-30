import subprocess

# Read current file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix loadSamples - replace </div> with </td> in the template
old_samples_td = '''<td class="px-6 py-4">${s.registry_number || '-'}</div>
                        <td class="px-6 py-4">${s.sample_number}</div>
                        <td class="px-6 py-4">${s.current_quantity} ${s.unit}</div>
                        <td class="px-6 py-4">${s.storage_condition}</div>
                        <td class="px-6 py-4">${s.storage_location || '-'}</div>
                        <td class="px-6 py-4"><span class="px-2 py-1 bg-green-600/20 text-green-400 rounded text-sm">${s.status}</span></div>
                    </div>'''

new_samples_td = '''<td class="px-6 py-4">${s.registry_number || '-'}</td>
                        <td class="px-6 py-4">${s.sample_number}</td>
                        <td class="px-6 py-4">${s.current_quantity} ${s.unit}</td>
                        <td class="px-6 py-4">${s.storage_condition}</td>
                        <td class="px-6 py-4">${s.storage_location || '-'}</td>
                        <td class="px-6 py-4"><span class="px-2 py-1 bg-green-600/20 text-green-400 rounded text-sm">${s.status}</span></td>
                    </tr>'''

if old_samples_td in content:
    content = content.replace(old_samples_td, new_samples_td)
    
    with open('/tmp/index_fix_samples.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_fix_samples.html', 'samplika_api:/app/static/index.html'])
    print('Fixed loadSamples - changed </div> to </td>')
else:
    print('Pattern not found')
