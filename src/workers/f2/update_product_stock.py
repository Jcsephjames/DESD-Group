"""Update all editable fields of a published product (F2 full product edit)."""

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


def _valid_date(value):
    if value is None or value == "":
        return True
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _is_in_season(start, end, today=None):
    if today is None:
        today = date.today()
    if not start or not end:
        return False
    if isinstance(start, str):
        start = date.fromisoformat(start)
    if isinstance(end, str):
        end = date.fromisoformat(end)
    return start <= today <= end


def update_product_stock(job, base_url):
    """Apply a validated full product update to a published listing."""
    variables = job["variables"]
    producer_id = variables.get("producerId")
    product_id = variables.get("productId")

    if isinstance(product_id, str) and product_id.isascii() and product_id.isdecimal():
        product_id = int(product_id)
    if isinstance(producer_id, str) and producer_id.isascii() and producer_id.isdecimal():
        producer_id = int(producer_id)

    # Prefer the standardised product produced by validation when present.
    std = variables.get("standardisedProduct") or {}

    name = std.get("name") or variables.get("productName")
    description = std.get("description") or variables.get("description")
    category = std.get("category") or variables.get("category")
    farm_origin = std.get("farm_origin") or variables.get("farmOrigin")
    price = std.get("price") or variables.get("price")
    quantity = std.get("quantity") if std.get("quantity") is not None else variables.get("quantity")
    availability_start = std.get("availability_start") or variables.get("availabilityStartDate")
    availability_end = std.get("availability_end") or variables.get("availabilityEndDate")
    harvest_date = std.get("harvest_date")
    best_before_date = std.get("best_before_date")
    allergens = std.get("allergens")
    organic = std.get("organic") if "organic" in std else variables.get("organic")
    certificate_id = std.get("certificate_id") if "certificate_id" in std else variables.get("certificateId")

    error = ""
    is_available = False
    availability_reason = ""
    certification_changed = False

    if type(producer_id) is not int or not (1 <= producer_id <= 2**53 - 1):
        error = "Enter a positive whole-number producer ID."
    elif type(product_id) is not int or not (1 <= product_id <= 2**63 - 1):
        error = "Enter a positive whole-number product ID."
    elif type(quantity) is not int or not (0 <= quantity <= 2**31 - 1):
        error = "Enter a whole-number quantity between 0 and 2147483647."
    elif any(not _valid_date(d) for d in (availability_start, availability_end, harvest_date, best_before_date) if d):
        error = "One or more dates are invalid. Use YYYY-MM-DD."
    elif variables.get("detailsValid") is not True:
        error = "The product update must pass validation."
    else:
        try:
            with psycopg.connect() as connection, connection.cursor() as cursor:
                cursor.execute(
                    "SELECT certificate_id, organic FROM products "
                    "WHERE id = %s AND producer_id = %s AND publication_status = 'published' "
                    "FOR UPDATE",
                    (product_id, producer_id),
                )
                current = cursor.fetchone()
                if current is None:
                    error = "No matching published product found."
                else:
                    old_cert, old_organic = current
                    new_cert = certificate_id if organic else None
                    certification_changed = (bool(organic) != bool(old_organic)) or (new_cert != old_cert)

                    cursor.execute(
                        """
                        UPDATE products
                        SET name = %s,
                            description = %s,
                            category = %s,
                            farm_origin = %s,
                            price = %s,
                            quantity = %s,
                            availability_start = %s,
                            availability_end = %s,
                            harvest_date = %s,
                            best_before_date = %s,
                            allergens = %s,
                            organic = %s,
                            certificate_id = %s,
                            certification_status = %s
                        WHERE id = %s AND producer_id = %s AND publication_status = 'published'
                        RETURNING quantity, availability_start, availability_end
                        """,
                        (
                            name, description, category, farm_origin, price, quantity,
                            availability_start, availability_end,
                            harvest_date or None, best_before_date or None,
                            allergens or None,
                            bool(organic),
                            new_cert,
                            "verified" if organic else "not_required",
                            product_id, producer_id,
                        ),
                    )
                    row = cursor.fetchone()
                    if row is None:
                        error = "Update rejected because the product is no longer published."
                    else:
                        if new_cert is not None and certification_changed:
                            cursor.execute(
                                "INSERT INTO certificate_checks (product_id, certificate_id, outcome) "
                                "VALUES (%s, %s, 'verified')",
                                (product_id, new_cert),
                            )
                        saved_quantity, saved_start, saved_end = row
                        if isinstance(saved_start, date):
                            saved_start = saved_start.isoformat()
                        if isinstance(saved_end, date):
                            saved_end = saved_end.isoformat()

                        in_season = _is_in_season(saved_start, saved_end)
                        if saved_quantity > 0 and in_season:
                            is_available = True
                            availability_reason = "In stock and currently in season."
                        elif saved_quantity <= 0:
                            is_available = False
                            availability_reason = "Out of stock (quantity is zero)."
                        else:
                            is_available = False
                            availability_reason = "Out of season."
        except Exception as exc:
            error = f"Database update failed: {exc}"

    post(
        base_url,
        f"jobs/{job['jobKey']}/completion",
        {
            "variables": {
                "stockUpdated": not bool(error),
                "stockUpdateError": error,
                "isAvailable": is_available,
                "availabilityReason": availability_reason,
                "certificationChanged": certification_changed,
                "quantity": quantity,
                "availabilityStartDate": availability_start,
                "availabilityEndDate": availability_end,
            }
        },
    )
