# Read the file as UTF-16 LE (little-endian, common for Windows)
try:
    with open('C:\\sample_registry\\static\\index_backup.html', 'r', encoding='utf-16') as f:
        content = f.read()
    print(f"Read {len(content)} characters as UTF-16")
    
    # Write as UTF-8 without BOM
    with open('C:\\sample_registry\\static\\index_utf8_correct.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Written as UTF-8")
    
    # Verify
    with open('C:\\sample_registry\\static\\index_utf8_correct.html', 'r', encoding='utf-8') as f:
        verify = f.read(100)
    print(f"First 100 chars: {verify}")
    
except Exception as e:
    print(f"Error: {e}")
    # Try UTF-16 BE
    try:
        with open('C:\\sample_registry\\static\\index_backup.html', 'r', encoding='utf-16-be') as f:
            content = f.read()
        with open('C:\\sample_registry\\static\\index_utf8_correct.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print("Written as UTF-8 (from UTF-16 BE)")
    except Exception as e2:
        print(f"UTF-16 BE also failed: {e2}")
