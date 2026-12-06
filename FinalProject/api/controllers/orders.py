import random
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response, Depends
from ..models import orders as model
from ..models import order_details as detail_model
from ..models import menu_items as menu_model
from sqlalchemy.exc import SQLAlchemyError
from ..models.customers import Customer

STATUS_FLOW = {
    "ordered": ["preparing", "cancelled"],
    "preparing": ["finished", "cancelled"],
}

ACTIVE_STATUSES = ["ordered", "preparing"]

TRACKING_NUMBER_ATTEMPTS = 10


def _db_error(e):
    orig = getattr(e, "orig", None)
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(orig or e))


def _generate_tracking_number(db: Session):
    for _ in range(TRACKING_NUMBER_ATTEMPTS):
        number = random.randint(100000000, 999999999)
        exists = db.query(model.Order.order_id).filter(model.Order.order_tracking_number == number).first()
        if not exists:
            return number
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Could not generate a unique tracking number")


def create(db: Session, request):
    try:

        # None -> guest checkout 
        if request.customer_id is not None:
            if db.get(Customer, request.customer_id) is None:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST, "Customer not found"
                )
            
        quantities = {}
        for item in request.items:
            quantities[item.menu_id] = quantities.get(item.menu_id, 0) + item.quantity

        menu_items = {}
        for menu_id in quantities:
            menu_item = db.query(menu_model.MenuItem).filter(menu_model.MenuItem.menu_id == menu_id).first()
            if not menu_item:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail=f"Menu item {menu_id} not found!")
            menu_items[menu_id] = menu_item

        total = Decimal("0.00")
        lines = []
        for menu_id, quantity in quantities.items():
            price = Decimal(str(menu_items[menu_id].item_price))
            subtotal = (price * quantity).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            total += subtotal
            lines.append((menu_id, quantity, price, subtotal))

        new_order = model.Order(
            customer_id=request.customer_id,
            order_tracking_number=_generate_tracking_number(db),
            order_status="ordered",
            order_type=request.order_type,
            order_price=total,
        )
        db.add(new_order)
        db.flush()

        for menu_id, quantity, price, subtotal in lines:
            db.add(detail_model.OrderDetail(
                order_id=new_order.order_id,
                menu_id=menu_id,
                order_quantity=quantity,
                item_price=price,
                order_subtotal=subtotal,
            ))

        db.commit()
        db.refresh(new_order)
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        raise _db_error(e)

    return new_order


def read_all(db: Session, order_status=None):
    try:
        query = db.query(model.Order)
        if order_status:
            query = query.filter(model.Order.order_status == order_status)
        result = query.all()
    except SQLAlchemyError as e:
        raise _db_error(e)
    return result


def read_active(db: Session):
    try:
        result = (
            db.query(model.Order)
            .filter(model.Order.order_status.in_(ACTIVE_STATUSES))
            .order_by(model.Order.order_id.asc())
            .all()
        )
    except SQLAlchemyError as e:
        raise _db_error(e)
    return result


def track(db: Session, tracking_number):
    try:
        order = db.query(model.Order).filter(model.Order.order_tracking_number == tracking_number).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tracking number not found!")
    except SQLAlchemyError as e:
        raise _db_error(e)
    return order


def read_one(db: Session, item_id):
    try:
        item = db.query(model.Order).filter(model.Order.order_id == item_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Id not found!")
    except SQLAlchemyError as e:
        raise _db_error(e)
    return item


def update(db: Session, item_id, request):
    try:
        item = db.query(model.Order).filter(model.Order.order_id == item_id)
        if not item.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Id not found!")
        update_data = request.model_dump(exclude_unset=True)
        item.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise _db_error(e)
    return item.first()


def update_status(db: Session, item_id, request):
    try:
        order = db.query(model.Order).filter(model.Order.order_id == item_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Id not found!")

        new_status = request.order_status
        if new_status not in STATUS_FLOW.get(order.order_status, []):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot change status from '{order.order_status}' to '{new_status}'",
            )

        order.order_status = new_status
        db.commit()
        db.refresh(order)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        raise _db_error(e)
    return order


def delete(db: Session, item_id):
    try:
        item = db.query(model.Order).filter(model.Order.order_id == item_id)
        if not item.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Id not found!")
        item.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise _db_error(e)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#User Story 4: Payment Proceesing
def process_payment(db, item_id, request):
    order=db.query(model.Order).filter(model.Order.order_id==item_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found!")
    if order.transaction_status=="Successful":
        raise HTTPException(status_code=409, detail="Order has already been paid")
    order.card_number=request.card_number
    order.payment_type= request.payment_type
    if request.simulate_success:
        order.transaction_status = "Successful"
    else:
        order.transaction_status = "Failed"
    db.commit()
    db.refresh(order)
    return {
        "item_id": order.order_id,
        "order_prices": order.order_price,
        "card_number": order.card_number,
        "payment_type": order.payment_type,
        "transaction_status": order.transaction_status
    }
