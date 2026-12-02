from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError
from ..models import menu_items as model

def create(db: Session, request):
    new_item = model.MenuItem(
        item_name=request.item_name,
        item_ingredients=request.item_ingredients,
        item_price=request.item_price,
        item_calories=request.item_calories,
        item_category=request.item_category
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
        return db.query(model.MenuItem).all()
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
def read_one(db : Session, item_id):
    item = db.query(model.MenuItem).filter(
        model.MenuItem.menu_id == item_id
    ).first()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    return item

def update(db: Session, item_id, request):
    item = db.query(model.MenuItem).filter(
        model.MenuItem.menu_id == item_id
    )

    if not item.first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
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
    item = db.query(model.MenuItem).filter(
        model.MenuItem.menu_id == item_id
    )

    if not item.first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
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
