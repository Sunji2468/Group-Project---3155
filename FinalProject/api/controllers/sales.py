from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import orders as model

def get_sales_summary(db:Session):
    orders=db.query(model.Order).filter(model.Order.transaction_status == "Successful").all()
    total_sales=len(orders)

    total_revenue= sum(float(order.order_price)for order in orders)

    average_order_value= (
        total_revenue/total_sales
        if total_sales >0
        else 0)
    return {
        "total_sales": total_sales,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": round(average_order_value, 2)

    }

def get_daily_sales(db:Session, sales_date):
    orders= db.query(model.Order).filter(func.date(model.Order.order_date)== sales_date,
                                         model.Order.transaction_status == "Successful").all()

    return {
        "sales_date": sales_date,
        "total_sales": len(orders),
        "total_revenue": round(sum(float(order.order_price)for order in orders), 2)
    }