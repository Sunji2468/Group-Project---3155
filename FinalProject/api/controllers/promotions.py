from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError
from ..models import promotions as model
from datetime import date

def create(db: Session, request):
    new_item = model.Promotion(
        promotion_code=request.promotion_code,
        expiration_date=request.expiration_date,
        discount_amount=request.discount_amount,
        discount_type=request.discount_type
    )

    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    return new_item

def read_all(db: Session):
    try:
        return db.query(model.Promotion).all()
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

def read_one(db: Session, item_id):
    item = db.query(model.Promotion).filter(
        model.Promotion.promotion_id == item_id
    ).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion not found"
        )
    return item

def update(db: Session, item_id, request):
    item = db.query(model.Promotion).filter(
        model.Promotion.promotion_id == item_id
    )

    if not item.first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion not found"
        )
    
    try:
        update_data = request.model_dump(exclude_unset=True)
        item.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    return item.first()

def delete(db: Session, item_id):
    item = db.query(model.Promotion).filter(
        model.Promotion.promotion_id == item_id
    )

    if not item.first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion not found"
        )
    
    try:
        item.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#Find promotion code by its code and make sure it exists and that it is not expired, returning promotion if vaild
def validate_promotion(db: Session, promotion_code: str):
    promotion = db.query(model.Promotion).filter(
        model.Promotion.promotion_code == promotion_code
    ).first()

    if not promotion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Promotion code not found"
        )
    
    if promotion.expiration_date and promotion.expiration_date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Promotiom code has expired"
        )
    return promotion
    