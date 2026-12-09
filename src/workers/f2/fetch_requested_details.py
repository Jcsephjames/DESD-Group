"""Load the full current details of a published product for the F2 edit form."""

import json
from datetime import date
from decimal import Decimal
from urllib.request import Request, urlopen

import psycopg

# All editable product fields (plus name for display)
FIELDS = (
    "name",
    "description",
    "category",
    "farm_origin",
    "price",
    "quantity",
    "availability_start",
    "availability_end",
    "harvest_date",
    "best_before_date",
    "allergens",
    "organic",
    "certificate_id",
)


def fetch_product_details(job, base_url, *, send=None):
    """Pre-fill the product edit form with the current published product values."""
    variables = job["variables"]
    producer_id = variables.get("producerId")
    product_id = variables.get("productId")

    if isinstance(producer_id, str) and producer_id.isascii() and producer_id.isdecimal():
        producer_id = int(producer_id)
    if isinstance(product_id, str) and product_id.isascii() and product_id.isdecimal():
        product_id = int(product_id)

    if (type(producer_id) is not int or not 1 <= producer_id <= 2**53 - 1
            or type(product_id) is not int or not 1 <= product_id <= 2**63 - 1):
        raise ValueError("Enter valid producer and product IDs.")

    with psycopg.connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {', '.join(FIELDS)} FROM products "
            "WHERE producer_id = %s AND id = %s AND publication_status = 'published'",
            (producer_id, product_id),
        )
        row = cursor.fetchone()

    if row is None:
        raise ValueError("No published product matches that producer and product ID.")

    product = {}
    for field, value in zip(FIELDS, row):
        if isinstance(value, date):
            product[field] = value.isoformat()
        elif isinstance(value, Decimal):
            product[field] = format(value, ".2f")
        else:
            product[field] = value

    payload = {
        "variables": {
            "currentProduct": product,
            "productName": product["name"],
            "description": product["description"],
            "category": product["category"],
            "farmOrigin": product["farm_origin"],
            "price": product["price"],
            "quantity": product["quantity"],
            "availabilityStartDate": product["availability_start"],
            "availabilityEndDate": product["availability_end"],
            "harvestDate": product["harvest_date"],
            "bestBeforeDate": product["best_before_date"],
            "allergens": product["allergens"] or "",
            "organic": product["organic"],
            "certificateId": product["certificate_id"] or "",
            "validationErrorSummary": "",
        }
    }

    path = f"jobs/{job['jobKey']}/completion"
    (send or post)(base_url, path, payload)


def post(base_url, path, payload):
    request = Request(
        f"{base_url.rstrip('/')}/{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        body = response.read()
    return json.loads(body) if body else None
