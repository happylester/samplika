import subprocess

# Read the correct UTF-8 file from host
with open('C:\\sample_registry\\static\\index_utf8_correct.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Write it to a temp file without BOM
with open('C:\\sample_registry\\static\\index_no_bom.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Created file without BOM")

# Now copy to container
subprocess.run(['docker', 'cp', 'C:\\sample_registry\\static\\index_no_bom.html', 'samplika_api:/app/static/index.html'])
print("Copied to container")

# Verify
result = subprocess.run(['docker', 'exec', 'samplika_api', 'head', '-1', '/app/static/index.html'], 
                       capture_output=True, text=True)
print("First line:", result.stdout.strip())
