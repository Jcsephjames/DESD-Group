"""Update stock for an existing published listing."""

from datetime import date
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import psycopg


def post(base_url, path, payload):
    request = Request(
        f"{base_url.rstrip('/')}/{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read()
        return json.loads(body) if body else None
    except HTTPError as error:
        detail = error.read().decode(errors="replace")
        raise RuntimeError(f"Camunda {path} returned HTTP {error.code}: {detail}") from error


def update_product_stock(job, base_url):
    variables = job["variables"]
    producer_id = variables.get("producerId")
    product_id = variables.get("productId")
    if (isinstance(product_id, str) and len(product_id) <= 19
            and product_id.isascii() and product_id.isdecimal()):
        product_id = int(product_id)
    quantity = variables.get("quantity")
    availability_start = variables.get("availabilityStartDate")
    availability_end = variables.get("availabilityEndDate")

    if (type(producer_id) is not int or not 1 <= producer_id <= 2**53 - 1
            or type(product_id) is not int or not 1 <= product_id <= 2**63 - 1):
        error = "Enter positive whole-number producer and product IDs."
    elif type(quantity) is not int or not 0 <= quantity <= 2**31 - 1:
        error = "Enter a whole-number quantity between 0 and 2147483647."
    elif any(value is not None and (not isinstance(value, str) or not _valid_date(value))
             for value in (availability_start, availability_end)):
        error = "Enter valid availability dates using YYYY-MM-DD."
    else:
        with psycopg.connect() as connection, connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE products
                SET quantity = %s,
                    availability_start = COALESCE(%s, availability_start),
                    availability_end = COALESCE(%s, availability_end)
                WHERE id = %s AND producer_id = %s AND publication_status = 'published'
                  AND COALESCE(%s, availability_start) <= COALESCE(%s, availability_end)
                RETURNING id
                """,
                (quantity, availability_start, availability_end, product_id, producer_id,
                 availability_start, availability_end),
            )
            updated = cursor.fetchone()
        error = "" if updated else "No matching product found or availability end precedes its start."

    post(base_url, f"jobs/{job['jobKey']}/completion", {
        "variables": {"stockUpdated": not error, "stockUpdateError": error},
    })


def _valid_date(value):
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True
