import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Remove all onclick attributes from report cards and replace with data-report-type
old_cards = [
    "onclick=\"generateReport('inventory_summary')\"",
    "onclick=\"generateReport('expiration_report')\"",
    "onclick=\"generateReport('withdrawal_history')\"",
    "onclick=\"generateReport('audit_trail')\"",
    "onclick=\"generateReport('consumption_forecast')\""
]

new_cards = [
    "data-report-type=\"inventory_summary\" class=\"card p-6 hover:bg-dark-700 transition-colors cursor-pointer report-btn\"",
    "data-report-type=\"expiration_report\" class=\"card p-6 hover:bg-dark-700 transition-colors cursor-pointer report-btn\"",
    "data-report-type=\"withdrawal_history\" class=\"card p-6 hover:bg-dark-700 transition-colors cursor-pointer report-btn\"",
    "data-report-type=\"audit_trail\" class=\"card p-6 hover:bg-dark-700 transition-colors cursor-pointer report-btn\"",
    "data-report-type=\"consumption_forecast\" class=\"card p-6 hover:bg-dark-700 transition-colors cursor-pointer report-btn\""
]

for old, new in zip(old_cards, new_cards):
    if old in content:
        content = content.replace(old, new)
        print(f"Replaced: {old[:50]}...")

# Add event listener at the end of script
old_end = "</script>"
new_end = """// Add event listeners for report buttons
        document.querySelectorAll('.report-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const type = this.getAttribute('data-report-type');
                console.log('Report button clicked:', type);
                generateReport(type);
            });
        });
        </script>"""

if old_end in content:
    content = content.replace(old_end, new_end)
    print("Added event listeners")

with open('/tmp/index_event.html', 'w', encoding='utf-8') as f:
    f.write(content)

subprocess.run(['docker', 'cp', '/tmp/index_event.html', 'samplika_api:/app/static/index.html'], check=True)
print("Done! Changed from onclick to addEventListener")
