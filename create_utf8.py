# Read the backup file as UTF-16 (Windows default)
with open('C:\\sample_registry\\static\\index_backup.html', 'r', encoding='utf-16') as f:
    content = f.read()

print(f"Read {len(content)} characters")
print(f"First 200 chars: {content[:200]}")

# Verify Russian text is present
if 'Дашборд' in content or 'Учёт' in content:
    print("Russian text found!")
else:
    print("WARNING: Russian text not found in expected form")
    # Check for garbled text
    print("Looking for common patterns...")

# Write as UTF-8 without BOM
with open('C:\\sample_registry\\static\\index_utf8_new.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Written as UTF-8")

# Verify
with open('C:\\sample_registry\\static\\index_utf8_new.html', 'rb') as f:
    first_bytes = f.read(20)
    print(f"First 20 bytes: {first_bytes}")
    if first_bytes[:2] == b'\xff\xfe':
        print("ERROR: UTF-16 BOM detected!")
    elif first_bytes[0:1] == b'<':
        print("OK: UTF-8 without BOM")
