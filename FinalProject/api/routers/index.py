
from . import orders, order_details, customers, menu_items, promotions, reviews, resource_management, sales


def load_routes(app):
    app.include_router(orders.router)
    app.include_router(order_details.router)
    app.include_router(customers.router)
    app.include_router(menu_items.router)
    app.include_router(promotions.router)
    app.include_router(reviews.router)
    app.include_router(resource_management.router)
    app.include_router(sales.router)