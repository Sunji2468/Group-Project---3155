from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from ..controllers import sales as controller
from ..schemas import sales as schema
from ..dependencies.database import get_db

router= APIRouter( prefix= "/sales", tags =["Sales Analytics"])

@router.get("/summary", response_model= schema.SaleSummary)
def get_sales_summary(db: Session = Depends(get_db)):
    return controller.get_sales_summary(db)

@router.get("/daily", response_model=schema.DailySales)
def get_daily_sales(
        sales_date: date,
        db: Session = Depends(get_db)
):
    return controller.get_daily_sales(db, sales_date)

