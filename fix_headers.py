import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix all </th> to </div> in headers
content = content.replace('</th>', '</div>')

# Also fix </tr> that might remain
content = content.replace('</tr>', '')

# Fix </tbody> and </table> remnants
content = content.replace('</tbody>', '')
content = content.replace('</table>', '')

with open('/tmp/index_fix_headers.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_fix_headers.html', 'samplika_api:/app/static/index.html'], check=True)
print("Fixed header tags - changed </th> to </div>")
