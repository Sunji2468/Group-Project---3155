Online Restaurant Ordering System

Staff Training Guide

Purpose: 

This guide provides basic instructions for restaurant staff on how to use and manage the Online Restaurant Ordering System. The system uses a FastAPI backend connected to MySQL database, and its functionality can be accessed and tested through Swagger.

The system allows staff to view and manage customer orders, update order statuses, review menu information, view customer feedback, and work with promotions.


Starting the System

Before using the system. The API server must be running. Start the server using:

Python -m uvicorn api.main:app –reload –port 8002

Once the server is running, open Swagger in a browser at:

http://127.0.0.1:8002/docs

Swagger displays the available system endpoints and allows staff to test the system functionality.

Viewing Customer Orders

Staff can view existing customer orders from the Orders section.

Use:

GET/orders/

This displays all orders currently stored in the system.

Staff can view one specific order by using:
GET/orders/{item_id}

Enter the order ID to retrieve that individual order.

Order information can include the order number, order type, price, payment information, and current order status.

Updating an Order Status

Restaurant staff can update an order as it moves through the preparation process.

Use:

PATCH/orders/{item_id}/status

Enter the ID of the order that needs to be updated.

For example, an order may begin with the status: Ordered

And later be changed to: preparing

The system validates status changes and prevents invalid updates, such as changing an order from ordered to ordered again. This allows restaurant staff to keep the customer’s order status current.

Viewing Menu Items


Staff can view all available menu items using:

GET/menuitems/

Each menu item can contain information such as:
Item name
Ingredients
Price
Calories
Category

	A specific menu item can also be viewed using:
	
	Get/menuitems/{item_id}
	
	These endpoints allow staff to confirm menu information stored in the system.

Managing Promotions and Discount Codes

Promotions can be stored and validated through the Promotions section.

A promotion code can be checked using:

GET/promotions/validate/{promotion_code}

The system returns different responses depending on the promotion:

200 - The promotion code is valid
400 - The promotion code has expired
404 - The promotion code does not exist

	This allows staff to verify whether a customer’s promotion code is valid.

Viewing Customer Reviews and Ratings

	Customer feedback can be viewed through the Reviews section.
	
	Use: 
	
	GET/reviews/

	Reviews include written customer feedback and a rating between 1 and 5 stars.

	A specific review can also be viewed using:

	GET/reveiws/{item_id}

This allows restaurant staff or management to review customer feedback and identify areas where service or menu quality may be improved.

Viewing customer Information
Customer records can be viewed using:
GET/customers/

A specific customer can be retrieved using:
GET/customers/{item_id}

Customer records may contain information such as:
Customer name
Email
Phone number
Address
	
Staff should only use customer information when necessary for restaurant operations.

Response Codes

200 - Successful Request
201 - Created
204 - No Content
400 - Bad Request
404 - Not Found

These response codes help staff determine whether an operation was successful.

Conclusion:

The Online Restaurant Ordering System provides restaurant staff with tools to manage important restaurant operations through the API. By using the available Swagger endpoints, staff can view customer orders, update order statuses, review menu information, validate promotions, view customer information, and monitor customer reviews. This documentation can also be used as introductory training material for new staff members learning how to use the system.




