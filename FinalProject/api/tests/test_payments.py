from unittest.mock import MagicMock
from fastapi import HTTPException
import pytest
from ..controllers.orders import process_payment
from ..schemas.orders import PaymentRequest

#Test successful payment
def test_successful_payment():
    db=MagicMock()

    order=MagicMock()
    order.order_id=1
    order.order_price= 15.99
    order.transaction_status= "Pending"

    db.query.return_value.filter.return_value.first.return_value=order

    request=PaymentRequest(card_number="1234", payment_type="Credit", simulate_success=True)

    result=process_payment(db=db,request=request,item_id=1)

    assert result["transaction_status"] == "Successful"
    assert result["card_number"] == "1234"
    assert result["payment_type"] == "Credit"
    db.commit.assert_called_once()

#Test failed payment
def test_failed_payment():
    db=MagicMock()

    order=MagicMock()
    order.order_id=1
    order.order_price= 15.99
    order.transaction_status= "Pending"

    db.query.return_value.filter.return_value.first.return_value=order

    request=PaymentRequest(card_number="1234", payment_type="Credit", simulate_success= False)

    result=process_payment( db=db, request=request, item_id=1)

    assert result["transaction_status"] == "Failed"

#Test payment for an order that does not exist
def test_order_not_found():
    db=MagicMock()

    db.query.return_value.filter.return_value.first.return_value = None

    request= PaymentRequest(card_number="1234", payment_type="Credit")

    with pytest.raises(HTTPException) as error:
        process_payment(db=db, request=request, item_id=999)

    assert error.value.status_code==404

#Test double payment
def test_duplicate_payment():
    db=MagicMock()

    order=MagicMock()
    order.transaction_status= ("Successful")

    db.query.return_value.filter.return_value.first.return_value=order

    request=PaymentRequest(card_number="1234", payment_type="Credit")

    with pytest.raises(HTTPException) as error:
        process_payment(db=db, request=request, item_id=1)

    assert error.value.status_code==409
    db.commit.assert_not_called()
