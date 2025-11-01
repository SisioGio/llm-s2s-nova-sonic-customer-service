import boto3
from datetime import datetime
import uuid
from decimal import Decimal
# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

general_table = dynamodb.Table('granforno-general')


menu_items = [
    {"name": "Ciabatta", "price": Decimal("3.50")},
    {"name": "Focaccia", "price": Decimal("4.00")},
    {"name": "Baguette", "price": Decimal("2.75")},
    {"name": "Pane Toscano", "price": Decimal("3.00")},
    {"name": "Grissini", "price": Decimal("1.50")},
    {"name": "Pane Integrale", "price": Decimal("3.20")},
    {"name": "Focaccia alle Olive", "price": Decimal("4.50")},
    {"name": "Pane ai Cereali", "price": Decimal("3.80")},
    {"name": "Rosetta", "price": Decimal("2.90")},
    {"name": "Pane al Latte", "price": Decimal("2.50")},
    {"name": "Pane con Semi di Lino", "price": Decimal("3.60")},
    {"name": "Ciabatta con Rosmarino", "price": Decimal("3.70")},
    {"name": "Pane Casereccio", "price": Decimal("3.40")},
    {"name": "Pane al Sesamo", "price": Decimal("3.30")},
    {"name": "Pane al Mais", "price": Decimal("3.10")},
]

response = general_table.update_item(
    Key={"id": "menu"},
    UpdateExpression="SET menu_items = :items",
    ExpressionAttributeValues={":items": menu_items}
)

print("Menu updated successfully.")