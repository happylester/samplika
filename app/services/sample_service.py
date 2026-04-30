from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.models.sample import Product, Series, Sample, StorageCondition, SampleStatus, Withdrawal, WithdrawalPurpose, StorageHistory, ConditionMonitoring
from app.schemas.sample import (
    ProductCreate, ProductUpdate, SeriesCreate, SeriesUpdate, 
    SampleCreate, SampleUpdate, StorageHistoryCreate, ConditionMonitoringCreate,
    WithdrawalCreate, ConsumptionForecastCreate
)


class ProductService:
    @staticmethod
    def get_products(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        product_type: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Product]:
        query = db.query(Product)
        
        if product_type:
            query = query.filter(Product.product_type == product_type)
        if search:
            query = query.filter(
                or_(
                    Product.name.ilike(f"%{search}%"),
                    Product.code.ilike(f"%{search}%"),
                    Product.manufacturer.ilike(f"%{search}%")
                )
            )
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_product(db: Session, product_id: int) -> Optional[Product]:
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def create_product(db: Session, product: ProductCreate) -> Product:
        db_product = Product(**product.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    
    @staticmethod
    def update_product(
        db: Session,
        product_id: int,
        product_update: ProductUpdate
    ) -> Optional[Product]:
        db_product = ProductService.get_product(db, product_id)
        if not db_product:
            return None
        
        update_data = product_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_product, field, value)
        
        db.commit()
        db.refresh(db_product)
        return db_product


class SeriesService:
    @staticmethod
    def get_series(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None
    ) -> List[Series]:
        from app.models.sample import SampleStatus
        
        query = db.query(Series)
        
        if status:
            try:
                query = query.filter(Series.status == SampleStatus(status))
            except ValueError:
                pass
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_series_by_id(db: Session, series_id: int) -> Optional[Series]:
        return db.query(Series).filter(Series.id == series_id).first()
    
    @staticmethod
    def create_series(db: Session, series: SeriesCreate) -> Series:
        expiration_date = datetime(
            series.release_date.year,
            series.release_date.month,
            series.release_date.day
        )
        from dateutil.relativedelta import relativedelta
        expiration_date = expiration_date + relativedelta(months=series.shelf_life_months)
        
        db_series = Series(
            **series.model_dump(),
            expiration_date=expiration_date
        )
        db.add(db_series)
        db.commit()
        db.refresh(db_series)
        return db_series
    
    @staticmethod
    def update_series(
        db: Session,
        series_id: int,
        series_update: SeriesUpdate
    ) -> Optional[Series]:
        db_series = SeriesService.get_series(db, series_id)
        if not db_series:
            return None
        
        update_data = series_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_series, field, value)
        
        db.commit()
        db.refresh(db_series)
        return db_series


class SampleService:
    @staticmethod
    def get_samples(db: Session, skip: int = 0, limit: int = 100) -> List[Sample]:
        """Получить список образцов"""
        return db.query(Sample).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_samples_simple(db: Session, skip: int = 0, limit: int = 100) -> List[Sample]:
        """Упрощённый метод для получения образцов без фильтров"""
        return db.query(Sample).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_samples_by_product(
        db: Session,
        product_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Sample]:
        return db.query(Sample).join(Series).filter(
            Series.product_id == product_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_samples_by_series(
        db: Session,
        series_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Sample]:
        return db.query(Sample).filter(
            Sample.series_id == series_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_sample(db: Session, sample_id: int) -> Optional[Sample]:
        return db.query(Sample).filter(Sample.id == sample_id).first()
    
    @staticmethod
    def create_sample(db: Session, sample: SampleCreate) -> Sample:
        db_sample = Sample(
            **sample.model_dump(),
            current_quantity=sample.current_quantity or sample.initial_quantity
        )
        db.add(db_sample)
        db.commit()
        db.refresh(db_sample)
        return db_sample
    
    @staticmethod
    def update_sample(
        db: Session,
        sample_id: int,
        sample_update: SampleUpdate
    ) -> Optional[Sample]:
        db_sample = SampleService.get_sample(db, sample_id)
        if not db_sample:
            return None
        
        update_data = sample_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_sample, field, value)
        
        db.commit()
        db.refresh(db_sample)
        return db_sample
    
    @staticmethod
    def create_storage_history(
        db: Session,
        sample_id: int,
        history: StorageHistoryCreate
    ):
        from app.models.sample import StorageHistory
        db_history = StorageHistory(**history.model_dump())
        db.add(db_history)
        db.commit()
        db.refresh(db_history)
        return db_history
    
    @staticmethod
    def get_storage_history(
        db: Session,
        sample_id: int
    ) -> List[StorageHistory]:
        from app.models.sample import StorageHistory
        return db.query(StorageHistory).filter(
            StorageHistory.sample_id == sample_id
        ).order_by(StorageHistory.change_date.desc()).all()
    
    @staticmethod
    def create_condition_monitoring(
        db: Session,
        sample_id: int,
        monitoring: ConditionMonitoringCreate
    ):
        from app.models.sample import ConditionMonitoring
        db_monitoring = ConditionMonitoring(**monitoring.model_dump())
        db.add(db_monitoring)
        db.commit()
        db.refresh(db_monitoring)
        return db_monitoring
    
    @staticmethod
    def get_condition_monitoring(
        db: Session,
        sample_id: int
    ) -> List[ConditionMonitoring]:
        from app.models.sample import ConditionMonitoring
        return db.query(ConditionMonitoring).filter(
            ConditionMonitoring.sample_id == sample_id
        ).order_by(ConditionMonitoring.monitoring_date.desc()).all()


class WithdrawalService:
    @staticmethod
    def create_withdrawal(
        db: Session,
        withdrawal: WithdrawalCreate
    ) -> Withdrawal:
        from app.models.sample import Withdrawal
        
        sample = SampleService.get_sample(db, withdrawal.sample_id)
        if not sample:
            raise ValueError("Sample not found")
        
        if sample.current_quantity < withdrawal.quantity:
            raise ValueError("Insufficient quantity")
        
        series = db.query(Series).filter(Series.id == sample.series_id).first()
        
        db_withdrawal = Withdrawal(
            **withdrawal.model_dump(),
            series_id=series.id
        )
        
        sample.current_quantity -= withdrawal.quantity
        if sample.current_quantity <= 0:
            sample.status = SampleStatus.DEPLETED
        
        db.add(db_withdrawal)
        db.commit()
        db.refresh(db_withdrawal)
        
        return db_withdrawal
    
    @staticmethod
    def get_sample_withdrawals(
        db: Session,
        sample_id: int,
        start_date: datetime = None,
        end_date: datetime = None,
        purpose: str = None
    ) -> List[Withdrawal]:
        from app.models.sample import Withdrawal
        
        query = db.query(Withdrawal).filter(
            Withdrawal.sample_id == sample_id
        )
        
        if start_date:
            query = query.filter(Withdrawal.withdrawal_date >= start_date)
        if end_date:
            query = query.filter(Withdrawal.withdrawal_date <= end_date)
        if purpose:
            query = query.filter(Withdrawal.purpose == purpose)
        
        return query.order_by(Withdrawal.withdrawal_date.desc()).all()
    
    @staticmethod
    def get_series_withdrawals(
        db: Session,
        series_id: int,
        start_date: datetime = None,
        end_date: datetime = None,
        purpose: str = None
    ) -> List[Withdrawal]:
        from app.models.sample import Withdrawal
        
        query = db.query(Withdrawal).filter(
            Withdrawal.series_id == series_id
        )
        
        if start_date:
            query = query.filter(Withdrawal.withdrawal_date >= start_date)
        if end_date:
            query = query.filter(Withdrawal.withdrawal_date <= end_date)
        if purpose:
            query = query.filter(Withdrawal.purpose == purpose)
        
        return query.order_by(Withdrawal.withdrawal_date.desc()).all()


class StatisticsService:
    @staticmethod
    def get_statistics(
        db: Session,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> dict:
        from app.models.sample import Withdrawal
        
        total_products = db.query(Product).count()
        total_series = db.query(Series).count()
        total_samples = db.query(Sample).count()
        active_samples = db.query(Sample).filter(
            Sample.status == SampleStatus.ACTIVE
        ).count()
        depleted_samples = db.query(Sample).filter(
            Sample.status == SampleStatus.DEPLETED
        ).count()
        
        now = datetime.utcnow()
        from dateutil.relativedelta import relativedelta
        expiring_soon = db.query(Sample).join(Series).filter(
            Series.expiration_date >= now,
            Series.expiration_date <= now + relativedelta(months=3)
        ).count()
        
        query = db.query(Withdrawal)
        if start_date:
            query = query.filter(Withdrawal.withdrawal_date >= start_date)
        if end_date:
            query = query.filter(Withdrawal.withdrawal_date <= end_date)
        total_withdrawals = query.count()
        
        return {
            "total_products": total_products,
            "total_series": total_series,
            "total_samples": total_samples,
            "active_samples": active_samples,
            "expiring_soon": expiring_soon,
            "depleted_samples": depleted_samples,
            "total_withdrawals": total_withdrawals,
        }
