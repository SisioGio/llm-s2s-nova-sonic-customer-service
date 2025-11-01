
import boto3
from datetime import datetime
import uuid
from decimal import Decimal
# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('granforno-orders')
counter_table = dynamodb.Table('granforno-general')

# Convert float values to Decimal
def convert_item(item):
    return {
        "product_name": item["product_name"],
        "quantity": int(item["quantity"])
       
    }
    
        
def create_order(items, order_id=None, order_date=None):
    """
    Create a new order in the granforno-order .

    Args:
        items (list of dict): List of ordered items. Each item must include
                              'product_name', 'quantity'.
        order_id (str, optional): Custom order ID. If not provided, one is generated.
        order_date (str, optional): Order date in ISO format. If not provided, current UTC time is used.
    """
    
    if not order_date:
        order_date = datetime.utcnow().isoformat()
    # Validate items
    if not isinstance(items, list) or not all(isinstance(item, dict) and 'product_name' in item and 'quantity' in item for item in items):
        raise ValueError("Items must be a list of dictionaries with 'product_name' and 'quantity'.")
    sanitized_items = [convert_item(i) for i in items]
    # Step 2: Increment
    current_id = get_next_order_id()
    new_id = current_id + 1

    # Step 3: Write it back
    counter_table.update_item(
        Key={"id": "counter"},
        UpdateExpression="SET order_id = :val",
        ExpressionAttributeValues={":val": new_id}
    )
    

    order_id= f"BK-{new_id:06}"

    order_data = {
        'order_id': order_id,
        'order_date': order_date,
        'items': sanitized_items
    }
    print(order_data)

    response = table.put_item(Item=order_data)
    
    return order_id, "Order created successfully"

def get_next_order_id():
    
    response = counter_table.get_item(Key={"id": "counter"})
    
    if "Item" not in response:
        raise ValueError("Counter item not found. Please initialize it with {'id': 'counter', 'order_id': 0}")

    current_id = int(response["Item"].get("order_id", 0))
    return current_id
    

# items = [
#     {"product_name": "Baguette", "quantity": 2, "price_per_unit": 1.99},
#     {"product_name": "Croissant", "quantity": 3, "price_per_unit": 2.5}
# ]

# create_order(items)


