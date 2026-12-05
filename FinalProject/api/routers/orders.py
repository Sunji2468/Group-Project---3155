from fastapi import APIRouter, Depends, FastAPI, status, Response
from sqlalchemy.orm import Session
from ..controllers import orders as controller
from ..schemas import orders as schema
from ..dependencies.database import engine, get_db

router = APIRouter(
    tags=['Orders'],
    prefix="/orders"
)


@router.post("/", response_model=schema.Order, status_code=status.HTTP_201_CREATED)
def create(request: schema.OrderPlace, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Order])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


@router.get("/{item_id}", response_model=schema.Order)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Order)
def update(item_id: int, request: schema.OrderUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.patch("/{item_id}/status", response_model=schema.Order)
def update_status(item_id: int, request: schema.OrderStatusUpdate, db: Session = Depends(get_db)):
    return controller.update_status(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}")
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)


#User Story 4: Payment Processing
@router.post("/{item_id}/payment")
def process_payment(
        item_id: int,
        request: schema.PaymentRequest,
        db: Session=Depends(get_db)
):
    return controller.process_payment(
        db=db,
        request=request,
        item_id=item_id
    )
