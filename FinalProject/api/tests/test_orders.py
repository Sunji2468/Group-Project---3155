import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from ..dependencies.database import Base, get_db
from ..models import (
    customers, promotions, orders, menu_items, order_details, reviews, resource_management,
)
from ..routers import orders as orders_router


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def client(db_session):
    app = FastAPI()
    app.include_router(orders_router.router)

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


@pytest.fixture
def menu(db_session):
    burger = menu_items.MenuItem(item_name="Burger", item_price=8.50)
    fries = menu_items.MenuItem(item_name="Fries", item_price=3.25)
    db_session.add_all([burger, fries])
    db_session.commit()
    return burger, fries


def place(client, items):
    return client.post("/orders/", json={"order_type": "pickup", "items": items})


def test_place_guest_order_calculates_total(client, menu):
    burger, fries = menu
    res = place(client, [
        {"menu_id": burger.menu_id, "quantity": 2},
        {"menu_id": fries.menu_id, "quantity": 1},
    ])
    assert res.status_code == 201
    data = res.json()
    assert data["customer_id"] is None
    assert data["order_status"] == "ordered"
    assert data["order_price"] == 20.25
    assert len(data["order_details"]) == 2


def test_unknown_menu_item_returns_404_and_saves_nothing(client, db_session, menu):
    res = place(client, [
        {"menu_id": menu[0].menu_id, "quantity": 1},
        {"menu_id": 9999, "quantity": 1},
    ])
    assert res.status_code == 404
    assert db_session.query(orders.Order).count() == 0
    assert db_session.query(order_details.OrderDetail).count() == 0


def test_empty_items_returns_422(client):
    assert place(client, []).status_code == 422


def test_status_moves_forward(client, menu):
    oid = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()["order_id"]
    res = client.patch(f"/orders/{oid}/status", json={"order_status": "preparing"})
    assert res.status_code == 200
    assert res.json()["order_status"] == "preparing"


def test_status_cannot_skip_or_go_backwards(client, menu):
    oid = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()["order_id"]
    skip = client.patch(f"/orders/{oid}/status", json={"order_status": "finished"})
    assert skip.status_code == 400
    client.patch(f"/orders/{oid}/status", json={"order_status": "preparing"})
    back = client.patch(f"/orders/{oid}/status", json={"order_status": "ordered"})
    assert back.status_code == 400

def test_guest_order_without_customer_id(client, menu):
    burger, _ = menu
    res = place(client, [{"menu_id": burger.menu_id, "quantity": 1}])

    assert res.status_code == 201
    data = res.json()
    assert data["customer_id"] is None
    assert data["order_status"] == "ordered"
    assert isinstance(data["order_tracking_number"], int)

def test_guest_order_can_be_read_back(client, menu):
    burger, _ = menu
    order_id = place(client, [{"menu_id": burger.menu_id, "quantity": 1}]).json()["order_id"]

    res = client.get(f"/orders/{order_id}")

    assert res.status_code == 200
    assert res.json()["order_id"] == order_id
    assert res.json()["customer_id"] is None

def test_track_order_by_tracking_number(client, menu):
    order = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()
    res = client.get(f"/orders/track/{order['order_tracking_number']}")
    assert res.status_code == 200
    assert res.json()["order_id"] == order["order_id"]
    assert res.json()["order_status"] == "ordered"
    assert client.get("/orders/track/1").status_code == 404


def test_staff_can_filter_orders_by_status(client, menu):
    first = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()
    second = place(client, [{"menu_id": menu[1].menu_id, "quantity": 1}]).json()
    client.patch(f"/orders/{second['order_id']}/status", json={"order_status": "preparing"})
    ordered = client.get("/orders/?status=ordered").json()
    assert [o["order_id"] for o in ordered] == [first["order_id"]]
    assert client.get("/orders/?status=bogus").status_code == 422


def test_active_orders_exclude_finished_and_cancelled_oldest_first(client, menu):
    ids = [place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()["order_id"] for _ in range(3)]
    client.patch(f"/orders/{ids[0]}/status", json={"order_status": "preparing"})
    client.patch(f"/orders/{ids[0]}/status", json={"order_status": "finished"})
    client.patch(f"/orders/{ids[1]}/status", json={"order_status": "cancelled"})
    active = client.get("/orders/active").json()
    assert [o["order_id"] for o in active] == [ids[2]]


def test_staff_can_cancel_but_not_after_finished(client, menu):
    oid = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()["order_id"]
    client.patch(f"/orders/{oid}/status", json={"order_status": "preparing"})
    client.patch(f"/orders/{oid}/status", json={"order_status": "finished"})
    res = client.patch(f"/orders/{oid}/status", json={"order_status": "cancelled"})
    assert res.status_code == 400
    other = place(client, [{"menu_id": menu[0].menu_id, "quantity": 1}]).json()["order_id"]
    res = client.patch(f"/orders/{other}/status", json={"order_status": "cancelled"})
    assert res.status_code == 200
    assert res.json()["order_status"] == "cancelled"
    assert client.patch(f"/orders/{other}/status", json={"order_status": "preparing"}).status_code == 400
