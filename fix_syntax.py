import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix the malformed HTML in loadSeries function
# The </div> on line 576 should not be there
old_code = """                    </div>
                `).join('');
            } catch (error) {
                document.getElementById('series-table').innerHTML = '<tr><td colspan="5" class="px-6 py-4 text-red-400">Ошибка загрузки</div></div>';"""

new_code = """                    </tr>
                `).join('');
            } catch (error) {
                document.getElementById('series-table').innerHTML = '<tr><td colspan="5" class="px-6 py-4 text-red-400">Ошибка загрузки</td></tr>';"""

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('/tmp/index_fixed.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_fixed.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed malformed HTML in loadSeries function")
else:
    print("Pattern not found exactly")
    # Try simpler fix
    if "</div>\n                `).join('');" in content:
        print("Found the problematic pattern")
        content = content.replace("</div>\n                `).join('');", "</tr>\n                `).join('');")
        with open('/tmp/index_fixed2.html', 'w', encoding='utf-8') as f:
            f.write(content)
        subprocess.run(['docker', 'cp', '/tmp/index_fixed2.html', 'samplika_api:/app/static/index.html'], check=True)
        print("Fixed with simpler replacement")
