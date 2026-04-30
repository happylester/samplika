with open('C:\\sample_registry\\index_current.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find samples-view and check around it
idx = content.find('samples-view')
if idx != -1:
    # Get 500 chars before
    before = content[max(0, idx-500):idx]
    print("=== 500 chars BEFORE samples-view ===")
    print(before[-500:])
    print("\n=== samples-view line ===")
    # Find the line containing samples-view
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'samples-view' in line:
            print(f"Line {i+1}: {line}")
            
    # Check for unclosed divs
    open_divs = before.count('<div')
    close_divs = before.count('</div>')
    print(f"\nBefore samples-view: {open_divs} <div, {close_divs} </div")
    if open_divs != close_divs:
        print(f"WARNING: {open_divs - close_divs} unclosed div tags!")
