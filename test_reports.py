import urllib.request
import json

report_types = ['summary', 'expiration_report', 'withdrawal_history', 'audit_trail', 'consumption_forecast']

for rt in report_types:
    try:
        url = 'http://localhost/withdrawals/reports'
        data = json.dumps({'report_type': rt}).encode()
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode())
        
        # Get full report
        report_url = f'http://localhost/withdrawals/reports/{result["id"]}'
        full = json.loads(urllib.request.urlopen(report_url).read().decode())
        
        summary = full.get('summary', '')
        print(f'{rt}:')
        print(f'  Summary: {summary[:100]}...' if len(summary) > 100 else f'  Summary: {summary}')
        print()
    except Exception as e:
        print(f'{rt}: ERROR - {str(e)[:50]}')
        print()
