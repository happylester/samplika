from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.schemas.sample import (
    ProductCreate, ProductUpdate, ProductResponse,
    SeriesCreate, SeriesUpdate, SeriesResponse,
    SampleCreate, SampleUpdate, SampleResponse,
    ConsumptionForecastCreate, ConsumptionForecastResponse
)
from app.services.sample_service import ProductService, SeriesService, SampleService
from app.services.report_service import ForecastService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=List[ProductResponse])
def read_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    product_type: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    products = ProductService.get_products(
        db,
        skip=skip,
        limit=limit,
        product_type=product_type,
        search=search
    )
    return products


@router.get("/{product_id}", response_model=ProductResponse)
def read_product(product_id: int, db: Session = Depends(get_db)):
    product = ProductService.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    return ProductService.create_product(db, product)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = ProductService.update_product(db, product_id, product_update)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/{product_id}/series", response_model=List[SeriesResponse])
def read_product_series(
    product_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    product = ProductService.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return SeriesService.get_series_by_product(db, product_id, skip, limit)


@router.get("/{product_id}/samples", response_model=List[SampleResponse])
def read_product_samples(
    product_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return SampleService.get_samples_by_product(db, product_id, skip, limit)


@router.get("/{product_id}/forecasts", response_model=List[ConsumptionForecastResponse])
def read_product_forecasts(
    product_id: int,
    db: Session = Depends(get_db)
):
    return ForecastService.get_product_forecasts(db, product_id)


@router.post("/{product_id}/forecasts", response_model=ConsumptionForecastResponse)
def create_forecast(
    product_id: int,
    forecast: ConsumptionForecastCreate,
    db: Session = Depends(get_db)
):
    product = ProductService.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return ForecastService.create_forecast(db, forecast)
