import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Alternative: Use div-based "table" instead of actual table element
# This avoids all table display issues
old_table_start = '''html = '<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;">';
                        html += '<thead><tr style="background-color:#374151;">';'''

new_table_start = '''// Use div-based layout for better compatibility
                        html = '<div style="overflow-x:auto;">';
                        // Header
                        html += '<div style="display:flex;background-color:#374151;font-weight:bold;font-size:12px;color:#d1d5db;">';'''

if old_table_start in content:
    content = content.replace(old_table_start, new_table_start)
    
    # Replace th with div
    old_th = '<th style="padding:12px 16px;text-align:left;font-size:12px;font-weight:bold;color:#d1d5db;border-bottom:1px solid #4b5563;">'
    new_th = '<div style="padding:12px 16px;text-align:left;flex:1;">'
    content = content.replace(old_th, new_th)
    
    # Close header tr and add closing div
    old_tr_close = '</tr></thead>'
    new_tr_close = '</div>'  # Close header flex div
    content = content.replace(old_tr_close, new_tr_close)
    
    # Replace tbody
    old_tbody = '<tbody style="background-color:#1f2937;">'
    new_tbody = ''  # Remove tbody
    content = content.replace(old_tbody, new_tbody)
    
    # Replace tr with div row
    old_tr = "html += '<tr style=\"display:table-row;\">';"
    new_tr = "html += '<div style=\"display:flex;border-bottom:1px solid #374151;\">';"
    content = content.replace(old_tr, new_tr)
    
    # Replace td with div cell
    old_td = '<td style="padding:8px 16px;font-size:14px;border-bottom:1px solid #374151;">'
    new_td = '<div style="padding:8px 16px;font-size:14px;flex:1;">'
    content = content.replace(old_td, new_td)
    
    # Close td and tr
    old_td_close = '</td>'
    new_td_close = '</div>'
    content = content.replace(old_td_close, new_td_close)
    
    old_tr_close2 = '</tr>'
    new_tr_close2 = '</div>'
    content = content.replace(old_tr_close2, new_tr_close2)
    
    # Close the outer div
    old_table_end = '</tbody></table></div>';
    new_table_end = '</div></div>';  # Close rows and outer div
    content = content.replace(old_table_end, new_table_end)

    with open('/tmp/index_div_table.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_div_table.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Converted table to div-based flex layout")
else:
    print("Pattern not found")
