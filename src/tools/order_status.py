"""
Order Status Lookup Tool
"""
import random
from datetime import datetime, timedelta
from typing import Optional

from langchain_core.tools import tool


# Simulated order database (in production, this would connect to actual order system)
SAMPLE_ORDERS = {
    "ORDER-12345": {
        "status": "shipped",
        "items": ["Wireless Headphones", "Phone Case"],
        "total": 89.99,
        "shipping_address": "123 Main St, New York, NY 10001",
        "tracking_number": "1Z999AA10123456784",
        "carrier": "UPS",
        "estimated_delivery": (datetime.now() + timedelta(days=2)).strftime("%B %d, %Y"),
        "order_date": (datetime.now() - timedelta(days=3)).strftime("%B %d, %Y")
    },
    "ORDER-67890": {
        "status": "processing",
        "items": ["Laptop Stand", "USB-C Hub", "Wireless Mouse"],
        "total": 156.50,
        "shipping_address": "456 Oak Ave, Los Angeles, CA 90001",
        "tracking_number": None,
        "carrier": None,
        "estimated_delivery": (datetime.now() + timedelta(days=5)).strftime("%B %d, %Y"),
        "order_date": (datetime.now() - timedelta(days=1)).strftime("%B %d, %Y")
    },
    "ORDER-11111": {
        "status": "delivered",
        "items": ["Bluetooth Speaker"],
        "total": 49.99,
        "shipping_address": "789 Pine Rd, Chicago, IL 60601",
        "tracking_number": "9400111899223033005492",
        "carrier": "USPS",
        "estimated_delivery": (datetime.now() - timedelta(days=1)).strftime("%B %d, %Y"),
        "order_date": (datetime.now() - timedelta(days=7)).strftime("%B %d, %Y"),
        "delivery_date": (datetime.now() - timedelta(days=1)).strftime("%B %d, %Y")
    }
}


def generate_random_order(order_id: str) -> dict:
    """Generate a random order for demo purposes."""
    statuses = ["processing", "shipped", "out_for_delivery", "delivered"]
    status = random.choice(statuses)
    
    items = random.sample([
        "Wireless Earbuds", "Smart Watch", "Tablet Case", 
        "Portable Charger", "Screen Protector", "Keyboard"
    ], k=random.randint(1, 3))
    
    order = {
        "status": status,
        "items": items,
        "total": round(random.uniform(25, 200), 2),
        "order_date": (datetime.now() - timedelta(days=random.randint(1, 10))).strftime("%B %d, %Y"),
    }
    
    if status in ["shipped", "out_for_delivery", "delivered"]:
        order["tracking_number"] = f"1Z{random.randint(100000000, 999999999)}"
        order["carrier"] = random.choice(["UPS", "FedEx", "USPS"])
    
    if status == "delivered":
        order["delivery_date"] = (datetime.now() - timedelta(days=random.randint(0, 2))).strftime("%B %d, %Y")
    else:
        order["estimated_delivery"] = (datetime.now() + timedelta(days=random.randint(1, 5))).strftime("%B %d, %Y")
    
    return order


@tool
def get_order_status(order_id: str) -> str:
    """
    Look up the status of a customer order.
    
    Use this tool when a customer asks about their order status, shipping information,
    tracking details, or delivery estimate. The order ID should be in the format
    ORDER-XXXXX or just the numeric portion.
    
    Args:
        order_id: The order ID to look up (e.g., "ORDER-12345" or "12345")
        
    Returns:
        Detailed order status information
    """
    # Normalize order ID
    order_id = order_id.upper().strip()
    if not order_id.startswith("ORDER-"):
        order_id = f"ORDER-{order_id}"
    
    # Look up order
    if order_id in SAMPLE_ORDERS:
        order = SAMPLE_ORDERS[order_id]
    elif order_id.startswith("ORDER-") and len(order_id) > 6:
        # Generate random order for demo
        order = generate_random_order(order_id)
    else:
        return (
            f"I couldn't find an order with ID '{order_id}'. Please check the order ID "
            f"and try again. You can find your order ID in your confirmation email or "
            f"your account order history.\n\n"
            f"If you continue to have issues, please provide your email address and "
            f"I can help look up your orders."
        )
    
    # Format response based on status
    status_messages = {
        "processing": "Your order is being prepared for shipment.",
        "shipped": "Your order has been shipped and is on its way!",
        "out_for_delivery": "Great news! Your order is out for delivery today!",
        "delivered": "Your order has been delivered!"
    }
    
    status_msg = status_messages.get(order["status"], "Order status is being updated.")
    
    # Build response
    response_parts = [
        f"📦 **Order Status: {order_id}**\n",
        f"Status: {order['status'].upper().replace('_', ' ')}",
        status_msg,
        f"\n**Order Details:**",
        f"- Order Date: {order['order_date']}",
        f"- Items: {', '.join(order['items'])}",
        f"- Total: ${order['total']:.2f}"
    ]
    
    if order.get("tracking_number"):
        response_parts.append(f"\n**Shipping Information:**")
        response_parts.append(f"- Carrier: {order.get('carrier', 'N/A')}")
        response_parts.append(f"- Tracking Number: {order['tracking_number']}")
    
    if order.get("delivery_date"):
        response_parts.append(f"- Delivered On: {order['delivery_date']}")
    elif order.get("estimated_delivery"):
        response_parts.append(f"- Estimated Delivery: {order['estimated_delivery']}")
    
    return "\n".join(response_parts)

