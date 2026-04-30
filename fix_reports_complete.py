with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix _generate_inventory_report - add imports
old = '''@staticmethod
    def _generate_inventory_report(db: Session, report: ReportCreate) -> tuple:
        samples = db.query(Sample).all()
        series = db.query(Series).all()
        products = db.query(Product).all()'''

new = '''@staticmethod
    def _generate_inventory_report(db: Session, report: ReportCreate) -> tuple:
        from app.models.sample import Product
        import json
        samples = db.query(Sample).all()
        series = db.query(Series).all()
        products = db.query(Product).all()'''

content = content.replace(old, new)

# Fix attribute access
content = content.replace('"registry_number": s.registry_number,', '"registry_number": s.series.registry_number,')
content = content.replace('"name": s.name,', '"name": s.series.product.name,')
content = content.replace('s.expiration_date.strftime', 's.series.expiration_date.strftime')
content = content.replace('(s.expiration_date - now).days', '(s.series.expiration_date - now).days')

# Add json import to other functions
content = content.replace(
    '''@staticmethod
    def _generate_expiration_report(db: Session, report: ReportCreate) -> tuple:
        from dateutil.relativedelta import relativedelta''',
    '''@staticmethod
    def _generate_expiration_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from dateutil.relativedelta import relativedelta'''
)

content = content.replace(
    '''@staticmethod
    def _generate_withdrawal_report(db: Session, report: ReportCreate) -> tuple:
        from app.models.sample import Withdrawal''',
    '''@staticmethod
    def _generate_withdrawal_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.sample import Withdrawal'''
)

content = content.replace(
    '''@staticmethod
    def _generate_audit_report(db: Session, report: ReportCreate) -> tuple:
        from app.models.sample import AuditLog''',
    '''@staticmethod
    def _generate_audit_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.sample import AuditLog'''
)

content = content.replace(
    '''@staticmethod
    def _generate_forecast_report(db: Session, report: ReportCreate) -> tuple:
        from app.models.report import ConsumptionForecast''',
    '''@staticmethod
    def _generate_forecast_report(db: Session, report: ReportCreate) -> tuple:
        import json
        from app.models.report import ConsumptionForecast'''
)

# Add ensure_ascii=False to json.dumps
content = content.replace('), indent=2, default=str)', '), indent=2, default=str, ensure_ascii=False)')

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed report_service.py')
