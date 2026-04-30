from datetime import datetime, timedelta
from app.models.sample import (
    Sample, StorageCondition, StorageHumidity, LightCondition, 
    SampleStatus, Product, ProductType, Series, Withdrawal, WithdrawalPurpose
)
from app.models.report import ConsumptionForecast
from faker import Faker
import random
import json

fake = Faker('ru_RU')


def generate_products(db, count: int = 10):
    """Генерация продуктов"""
    
    product_data = [
        ("Антибиотик Амоксициллин", ProductType.PHARMACEUTICAL, "ФармКомпания А"),
        ("Вакцина против гриппа", ProductType.PHARMACEUTICAL, "БиоВакс"),
        ("Гормон ЩитЖелез", ProductType.PHARMACEUTICAL, "ГормонФарм"),
        ("Иммунная сыворотка", ProductType.BIOLOGICAL, "ИммунноТех"),
        ("Фермент Амилаза", ProductType.BIOLOGICAL, "ФерментПродукт"),
        ("Пробиотик ЛактоБиф", ProductType.BIOLOGICAL, "Здоровье+"),
        ("Противовирусный Арбидол", ProductType.PHARMACEUTICAL, "ВирусБлок"),
        ("Витаминный комплекс", ProductType.PHARMACEUTICAL, "ВитаМин"),
        ("Эталонное вещество Кофеин", ProductType.CONTROL_STANDARD, "СтандартЛаб"),
        ("Химический реактив NaCl", ProductType.CHEMICAL, "ХимРеактив"),
    ]
    
    products = []
    for i in range(min(count, len(product_data))):
        name, ptype, manufacturer = product_data[i]
        
        product = Product(
            name=name,
            product_type=ptype,
            description=f"Контрольный препарат {name}",
            code=f"CODE-{str(i+1).zfill(4)}",
            registration_number=f"RU-{2020 + random.randint(0, 4)}-{random.randint(10000, 99999)}",
            manufacturer=manufacturer,
        )
        
        products.append(product)
    
    db.add_all(products)
    db.commit()
    
    return products


def generate_series(db, products, count: int = 30):
    """Генерация серий"""
    from dateutil.relativedelta import relativedelta
    
    series = []
    for i in range(count):
        product = random.choice(products)
        
        release_date = fake.date_time_between(start_date="-3y", end_date="-1m")
        
        if product.product_type == ProductType.PHARMACEUTICAL:
            shelf_life = random.choice([12, 18, 24, 36])
        elif product.product_type == ProductType.BIOLOGICAL:
            shelf_life = random.choice([6, 12, 18])
        elif product.product_type == ProductType.CONTROL_STANDARD:
            shelf_life = random.choice([24, 36, 60])
        else:
            shelf_life = random.choice([12, 24, 36])
        
        expiration_date = release_date + relativedelta(months=shelf_life)
        
        series_item = Series(
            product_id=product.id,
            batch_number=f"BATCH-{product.code}-{str(i+1).zfill(4)}",
            release_date=release_date,
            registry_number=f"SR-{release_date.year}-{str(i+1).zfill(4)}",
            shelf_life_months=shelf_life,
            expiration_date=expiration_date,
            status=SampleStatus.ACTIVE if expiration_date > datetime.utcnow() else SampleStatus.EXPIRED,
        )
        
        series.append(series_item)
    
    db.add_all(series)
    db.commit()
    
    return series


def generate_samples(db, series, count: int = 50):
    """Генерация контрольных образцов"""
    
    storage_conditions = [
        (StorageCondition.ROOM_TEMP, StorageHumidity.NORMAL, LightCondition.DARK),
        (StorageCondition.REFRIGERATED, StorageHumidity.CONTROLLED, LightCondition.DARK),
        (StorageCondition.FROZEN, StorageHumidity.LOW, LightCondition.DARK),
        (StorageCondition.FREEZE_DRIED, StorageHumidity.LOW, LightCondition.INDIRECT),
    ]
    
    locations = {
        StorageCondition.ROOM_TEMP: [("Склад А-1", "Зона 1"), ("Склад А-2", "Зона 2")],
        StorageCondition.REFRIGERATED: [("Холодильник Б-1", "Зона 3"), ("Холодильник Б-2", "Зона 4")],
        StorageCondition.FROZEN: [("Морозильник В-1", "Зона 5"), ("Морозильник В-2", "Зона 6")],
        StorageCondition.FREEZE_DRIED: [("Камера Г-1", "Зона 7"), ("Камера Г-2", "Зона 8")],
    }
    
    container_types = ["Стеклянный флакон", "Пластиковый контейнер", "Ампула", "Туба", "Банка"]
    
    samples = []
    now = datetime.utcnow()
    
    # Фильтруем серии, которые ещё не истекли
    valid_series = [s for s in series if s.expiration_date > now]
    
    # Создаём 10 образцов с истекающим сроком (7-30 дней)
    expiring_count = min(10, len(valid_series))
    expiring_series = random.sample(valid_series, expiring_count)
    
    for i, series_item in enumerate(expiring_series):
        condition, humidity, light = random.choice(storage_conditions)
        location, zone = random.choice(locations[condition])
        initial_qty = random.randint(100, 500)
        
        sample = Sample(
            series_id=series_item.id,
            sample_number=f"SMPL-{str(i+1).zfill(5)}",
            container_type=random.choice(container_types),
            container_id=f"CONT-{random.randint(1000, 9999)}",
            initial_quantity=initial_qty,
            current_quantity=initial_qty,
            unit="шт",
            storage_location=location,
            storage_zone=zone,
            storage_condition=condition,
            humidity=humidity,
            light_condition=light,
            temperature_min=-20 if condition == StorageCondition.FROZEN else 18,
            temperature_max=-5 if condition == StorageCondition.FROZEN else 25,
            status=SampleStatus.ACTIVE,
        )
        samples.append(sample)
    
    # Создаём 8 образцов с низким остатком (<20%)
    remaining_series = [s for s in valid_series if s not in expiring_series]
    low_qty_count = min(8, len(remaining_series))
    
    for i in range(low_qty_count):
        series_item = remaining_series[i]
        condition, humidity, light = random.choice(storage_conditions)
        location, zone = random.choice(locations[condition])
        initial_qty = random.randint(200, 500)
        current_qty = random.randint(int(initial_qty * 0.04), int(initial_qty * 0.19))
        
        sample = Sample(
            series_id=series_item.id,
            sample_number=f"SMPL-{str(len(expiring_series) + i + 1).zfill(5)}",
            container_type=random.choice(container_types),
            container_id=f"CONT-{random.randint(1000, 9999)}",
            initial_quantity=initial_qty,
            current_quantity=current_qty,
            unit="шт",
            storage_location=location,
            storage_zone=zone,
            storage_condition=condition,
            humidity=humidity,
            light_condition=light,
            temperature_min=-20 if condition == StorageCondition.FROZEN else 18,
            temperature_max=-5 if condition == StorageCondition.FROZEN else 25,
            status=SampleStatus.ACTIVE if current_qty > 0 else SampleStatus.DEPLETED,
        )
        samples.append(sample)
    
    # Остальные образцы - нормальные
    normal_count = count - len(samples)
    if normal_count > 0:
        used_series_ids = {s.id for s in expiring_series} | {s.id for s in remaining_series[:low_qty_count]}
        normal_series = [s for s in series if s.id not in used_series_ids and s.expiration_date > now]
        
        for i in range(min(normal_count, len(normal_series))):
            series_item = normal_series[i]
            condition, humidity, light = random.choice(storage_conditions)
            location, zone = random.choice(locations[condition])
            
            initial_qty = random.randint(100, 1000)
            withdrawn = random.randint(0, int(initial_qty * 0.3))
            
            sample = Sample(
                series_id=series_item.id,
                sample_number=f"SMPL-{str(len(samples) + i + 1).zfill(5)}",
                container_type=random.choice(container_types),
                container_id=f"CONT-{random.randint(1000, 9999)}",
                initial_quantity=initial_qty,
                current_quantity=initial_qty - withdrawn,
                unit="шт",
                storage_location=location,
                storage_zone=zone,
                storage_condition=condition,
                humidity=humidity,
                light_condition=light,
                temperature_min=-20 if condition == StorageCondition.FROZEN else 18,
                temperature_max=-5 if condition == StorageCondition.FROZEN else 25,
                status=SampleStatus.ACTIVE if (initial_qty - withdrawn) > 0 else SampleStatus.DEPLETED,
            )
            
            samples.append(sample)
    
    db.add_all(samples)
    db.commit()
    
    return samples


def generate_withdrawals(db, samples, count: int = 100):
    """Генерация записей об отборах"""
    
    purposes = [
        WithdrawalPurpose.STABILITY_TEST,
        WithdrawalPurpose.QUALITY_CONTROL,
        WithdrawalPurpose.CERTIFICATION,
        WithdrawalPurpose.AUDIT,
        WithdrawalPurpose.RESEARCH,
    ]
    
    analysis_types = [
        "Химический анализ",
        "Микробиологический анализ",
        "Физико-химический анализ",
        "Биологический анализ",
    ]
    
    withdrawals = []
    for _ in range(count):
        sample = random.choice(samples)
        if sample.current_quantity <= 0:
            continue
            
        max_withdraw = sample.current_quantity
        qty = random.randint(1, max(1, int(max_withdraw * 0.1)))
        
        withdrawal_date = fake.date_time_between(
            start_date="-2y",
            end_date="now"
        )
        
        series = db.query(Series).filter(Series.id == sample.series_id).first()
        
        withdrawal = Withdrawal(
            sample_id=sample.id,
            series_id=series.id,
            quantity=qty,
            purpose=random.choice(purposes),
            purpose_description=f"Плановый отбор для {random.choice(['проверки стабильности', 'контроля качества', 'сертификации'])}",
            analysis_type=random.choice(analysis_types),
            analysis_number=f"ANAL-{random.randint(1000, 9999)}",
            lab_name="Лаборатория №1",
            requested_by=fake.name(),
            approved_by=fake.name(),
            performed_by=fake.name(),
            result_status=random.choice(["passed", "passed_with_notes", "pending"]),
            withdrawal_date=withdrawal_date,
        )
        
        withdrawals.append(withdrawal)
        sample.current_quantity -= qty
        
        if sample.current_quantity <= 0:
            sample.status = SampleStatus.DEPLETED
    
    db.add_all(withdrawals)
    db.commit()
    
    return withdrawals


def generate_reminders(db, samples):
    """Генерация напоминаний"""
    from app.models.sample import Reminder
    
    reminders = []
    now = datetime.utcnow()
    
    for sample in samples:
        series = db.query(Series).filter(Series.id == sample.series_id).first()
        
        if series.expiration_date:
            days_until_exp = (series.expiration_date - now).days
            if 0 < days_until_exp < 90:
                reminder = Reminder(
                    sample_id=sample.id,
                    series_id=series.id,
                    reminder_type="expiration",
                    scheduled_date=now + timedelta(days=min(30, days_until_exp - 7)),
                    priority="high" if days_until_exp < 30 else "normal",
                    message=f"Образец истекает через {days_until_exp} дней",
                    ai_generated=True,
                    is_sent="pending",
                )
                reminders.append(reminder)
        
        if sample.status == SampleStatus.ACTIVE and sample.current_quantity < sample.initial_quantity * 0.2:
            reminder = Reminder(
                sample_id=sample.id,
                series_id=series.id,
                reminder_type="low_quantity",
                scheduled_date=now,
                priority="high",
                message=f"Низкий остаток образца ({sample.current_quantity} шт)",
                ai_generated=True,
                is_sent="pending",
            )
            reminders.append(reminder)
    
    db.add_all(reminders)
    db.commit()
    
    return reminders


def generate_forecasts(db, samples):
    """Генерация прогнозов расхода"""
    from app.models.report import ConsumptionForecast
    
    forecasts = []
    
    for sample in samples:
        if sample.status != SampleStatus.ACTIVE:
            continue
        
        withdrawals = db.query(Withdrawal).filter(
            Withdrawal.sample_id == sample.id
        ).order_by(Withdrawal.withdrawal_date.desc()).limit(6).all()
        
        if len(withdrawals) >= 2:
            total_consumed = sum(w.quantity for w in withdrawals)
            months_span = max(1, (withdrawals[0].withdrawal_date - withdrawals[-1].withdrawal_date).days / 30)
            avg_consumption = total_consumed / months_span
        else:
            avg_consumption = 10
        
        from dateutil.relativedelta import relativedelta
        if avg_consumption > 0:
            months_until_depletion = sample.current_quantity / avg_consumption
            months_int = int(months_until_depletion)
            depletion_date = datetime.utcnow() + relativedelta(months=months_int)
        else:
            depletion_date = None
        
        forecast = ConsumptionForecast(
            sample_id=sample.id,
            series_id=sample.series_id,
            current_quantity=sample.current_quantity,
            avg_monthly_consumption=round(avg_consumption, 2),
            projected_depletion_date=depletion_date,
            depletion_confidence=0.7 if len(withdrawals) >= 3 else 0.4,
            forecast_period_months=12,
            generated_by_ai=True,
        )
        
        forecasts.append(forecast)
    
    db.add_all(forecasts)
    db.commit()
    
    return forecasts


def seed_data(
    products_count: int = 10,
    series_count: int = 30,
    samples_count: int = 50,
    withdrawals_count: int = 100
):
    """Инициализация базы данных тестовыми данными"""
    
    from app.database import SessionLocal
    from app.models.sample import Product, Series, Sample, Withdrawal
    
    db = SessionLocal()
    
    try:
        print("Generating products...")
        products = generate_products(db, products_count)
        print(f"Created {len(products)} products")
        
        print("Generating series...")
        series = generate_series(db, products, series_count)
        print(f"Created {len(series)} series")
        
        print("Generating samples...")
        samples = generate_samples(db, series, samples_count)
        print(f"Created {len(samples)} samples")
        
        print("Generating withdrawals...")
        withdrawals = generate_withdrawals(db, samples, withdrawals_count)
        print(f"Created {len(withdrawals)} withdrawals")
        
        print("Generating reminders...")
        reminders = generate_reminders(db, samples)
        print(f"Created {len(reminders)} reminders")
        
        print("Generating forecasts...")
        forecasts = generate_forecasts(db, samples)
        print(f"Created {len(forecasts)} forecasts")
        
        print("\n=== Data seeding completed ===")
        print(f"Products: {db.query(Product).count()}")
        print(f"Series: {db.query(Series).count()}")
        print(f"Samples: {db.query(Sample).count()}")
        print(f"Withdrawals: {db.query(Withdrawal).count()}")
        
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
