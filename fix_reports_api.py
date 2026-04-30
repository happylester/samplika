with open('/app/app/services/report_service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix _generate_inventory_report - add import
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

# Fix registry_number (use series.registry_number instead of sample.registry_number)
old_sample = '"registry_number": s.registry_number,'
new_sample = '"registry_number": s.series.registry_number,\n                    "name": s.series.product.name,\n                    "sample_number": s.sample_number,'

content = content.replace(old_sample, new_sample)

with open('/app/app/services/report_service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed Product import and registry_number')
