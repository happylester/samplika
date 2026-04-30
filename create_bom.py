# Read the correct file
with open('C:\\sample_registry\\static\\index_final_utf8.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Write with UTF-8 BOM (proper bytes)
with open('C:\\sample_registry\\static\\index_with_bom.html', 'wb') as f:
    f.write(bytes([0xEF, 0xBB, 0xBF]))  # UTF-8 BOM
    f.write(content.encode('utf-8'))

print('Created file with UTF-8 BOM')
with open('C:\\sample_registry\\static\\index_with_bom.html', 'rb') as f:
    first = f.read(10)
    print('First 10 bytes hex:', first.hex())
    print('First 10 bytes:', first)
