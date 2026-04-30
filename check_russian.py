import subprocess

# Read file from container
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')

if result.returncode == 0:
    content = result.stdout
    # Check if Russian text is present
    if 'Дашборд' in content or 'Серии' in content:
        print("Russian text found in file - encoding is correct")
        # Show first 500 chars
        print("First 500 chars:", content[:500])
    else:
        print("Russian text NOT found - checking for garbled text...")
        # Check for common garbled patterns
        if 'Ð' in content or 'Ñ' in content:
            print("File might be in Latin-1 or Windows-1252")
        print("First 500 chars:", content[:500])
else:
    print("Error reading file:", result.stderr)
