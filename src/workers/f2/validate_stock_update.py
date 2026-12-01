"""Validate changes to a published product's stock and availability dates."""

from datetime import date, datetime
import json
from urllib.request import Request, urlopen

import psycopg

FIELDS = ("name", "quantity", "availability_start", "availability_end")


def normalize_date(value):
    if isinstance(value, date):
        return value.isoformat()
    if not isinstance(value, str):
        return None
    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value.strip(), date_format).date().isoformat()
        except ValueError:
            continue
    return None


def validate_stock_update(job, base_url):
    v = job["variables"]

    with psycopg.connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            "SELECT name, quantity, availability_start, availability_end FROM products "
            "WHERE id = %s AND producer_id = %s AND publication_status = 'published'",
            (int(v["productId"]), v["producerId"]),
        )
        row = cursor.fetchone()
    if row is None:
        raise ValueError("No published product matches that producer and product ID.")
    current = {
        field: value.isoformat() if isinstance(value, date) else value
        for field, value in zip(FIELDS, row)
    }
    product = {
        "name": current["name"],
        "quantity": v.get("quantity", current["quantity"]),
        "availability_start": normalize_date(
            v.get("availabilityStartDate", current["availability_start"])),
        "availability_end": normalize_date(
            v.get("availabilityEndDate", current["availability_end"])),
    }

    errors = {}
    quantity = product["quantity"]
    if type(quantity) is not int or not 0 <= quantity <= 2147483647:
        errors["quantity"] = "Enter a whole-number stock quantity between 0 and 2147483647."
    if product["availability_start"] is None:
        errors["availability_start"] = "Enter a valid availability start date."
    if product["availability_end"] is None:
        errors["availability_end"] = "Enter a valid availability end date."
    if (product["availability_start"] is not None
            and product["availability_end"] is not None
            and product["availability_start"] > product["availability_end"]):
        errors["availability_end"] = "Availability end must be on or after its start."

    result = {
        "detailsValid": not errors,
        "validationErrors": errors,
        "standardisedProduct": product if not errors else None,
    }
    post(base_url, f"jobs/{job['jobKey']}/completion", {"variables": {
        **result,
        "currentProduct": product,
        "productName": product["name"],
        "quantity": product["quantity"],
        "availabilityStartDate": product["availability_start"],
        "availabilityEndDate": product["availability_end"],
        "validationErrorSummary": "\n".join(
            f"- {field.replace('_', ' ')}: {msg}" for field, msg in errors.items()),
    }})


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