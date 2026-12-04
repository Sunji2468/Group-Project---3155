from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import promotions as controller
from ..schemas import promotions as schema
from ..dependencies.database import get_db

router = APIRouter(
    tags=["Promotions"],
    prefix="/promotions"
)

@router.post("/", response_model=schema.Promotion)
def create(
    request: schema.PromotionCreate,
    db: Session = Depends(get_db)
):
    return controller.create(db=db, request=request)

@router.get("/", response_model=list[schema.Promotion])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)

@router.get("/{item_id}", response_model=schema.Promotion)
def read_one(
    item_id: int,
    db: Session = Depends(get_db)
):
    return controller.read_one(db, item_id=item_id)

@router.put("/{item_id}", response_model=schema.Promotion)
def update(
    item_id: int,
    request: schema.PromotionUpdate,
    db: Session = Depends(get_db)
):
    return controller.update(
        db=db,
        request=request,
        item_id=item_id
    )

@router.delete("/{item_id}")
def delete(
    item_id: int,
    db: Session = Depends(get_db)
):
    return controller.delete(db=db, item_id=item_id)

#Added matching endpoint so Swagger calls function
@router.get("/validate/{promotion_code}", response_model=schema.Promotion)
def validate_promotion(
    promotion_code: str,
    db: Session = Depends(get_db)
):
    return controller.validate_promotion(
        db=db,
        promotion_code=promotion_code
    )