"""Validate a full product update (all fields) for an F2 edit."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
import re
from urllib.request import Request, urlopen


def standardize_date(value):
    if not isinstance(value, str):
        return value
    value = value.strip()
    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, date_format).date().isoformat()
        except ValueError:
            continue
    return value


def as_decimal(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        return None
    try:
        return Decimal(str(value).strip())
    except InvalidOperation:
        return None


def valid_date(value):
    if not isinstance(value, str):
        return False
    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat() == value
    except ValueError:
        return False


def required_error(product, field, label):
    if field not in product:
        return f"{label} field is missing."
    value = product[field]
    if value is None:
        return f"{label} field is null; a value is required."
    if isinstance(value, str) and not value.strip():
        return f"{label} field is empty."
    return None


def standardize(product):
    product = product.copy()
    for field in ("name", "description", "category", "farm_origin", "certificate_id", "allergens"):
        if isinstance(product.get(field), str):
            product[field] = product[field].strip()

    for field in ("best_before_date", "availability_start", "availability_end", "harvest_date"):
        if field in product and product[field] not in (None, ""):
            product[field] = standardize_date(product[field])

    price = as_decimal(product.get("price"))
    if price is not None and price.is_finite():
        try:
            if price == price.quantize(Decimal("0.01")):
                product["price"] = format(price, ".2f")
        except InvalidOperation:
            pass

    quantity = as_decimal(product.get("quantity"))
    if quantity is not None and quantity.is_finite() and quantity == quantity.to_integral_value():
        product["quantity"] = int(quantity)

    if product.get("organic") is False:
        product["certificate_id"] = None

    return product


def validate_product(product):
    if not isinstance(product, dict):
        return {
            "detailsValid": False,
            "validationErrors": {"product": "Product must be a JSON object."},
            "standardisedProduct": None,
        }

    product = standardize(product)
    errors = {}

    for field, label in (
        ("name", "Name"),
        ("description", "Description"),
        ("category", "Category"),
        ("farm_origin", "Farm origin"),
    ):
        problem = required_error(product, field, label)
        if problem:
            errors[field] = problem
        elif not isinstance(product[field], str):
            errors[field] = f"{label} must be text."

    price = as_decimal(product.get("price"))
    problem = required_error(product, "price", "Price")
    if problem:
        errors["price"] = problem
    elif price is None:
        errors["price"] = "Price must be a number, such as 2.50."
    elif not price.is_finite():
        errors["price"] = "Price cannot be NaN or infinity."
    elif price < 0:
        errors["price"] = "Price cannot be negative."
    elif price > Decimal("99999999.99"):
        errors["price"] = "Price must be at most 99999999.99."
    else:
        try:
            if price != price.quantize(Decimal("0.01")):
                errors["price"] = "Price must have no more than two decimal places."
        except InvalidOperation:
            errors["price"] = "Price exceeds supported decimal precision."

    quantity = as_decimal(product.get("quantity"))
    problem = required_error(product, "quantity", "Quantity")
    if problem:
        errors["quantity"] = problem
    elif quantity is None:
        errors["quantity"] = "Quantity must be a number."
    elif not quantity.is_finite():
        errors["quantity"] = "Quantity cannot be NaN or infinity."
    elif quantity < 0:
        errors["quantity"] = "Quantity cannot be negative."
    elif quantity > 2147483647:
        errors["quantity"] = "Quantity must be at most 2147483647."
    elif quantity != quantity.to_integral_value():
        errors["quantity"] = "Quantity must be a whole number."

    for field in ("availability_start", "availability_end", "best_before_date", "harvest_date"):
        value = product.get(field)
        label = field.replace("_", " ").capitalize()
        if field in ("best_before_date", "harvest_date") and value in (None, ""):
            product.pop(field, None)
            continue
        problem = required_error(product, field, label)
        if problem:
            errors[field] = problem
        elif not isinstance(value, str):
            errors[field] = f"{label} must be a date supplied as text."
        elif not valid_date(value):
            if re.fullmatch(r"(?:\d{4}-\d{1,2}-\d{1,2}|\d{1,2}/\d{1,2}/\d{4})", value or ""):
                errors[field] = f"{label} is not a real calendar date."
            else:
                errors[field] = f"{label} has an incorrect date format; use YYYY-MM-DD or DD/MM/YYYY."

    start = product.get("availability_start")
    end = product.get("availability_end")
    if "availability_start" not in errors and "availability_end" not in errors:
        if start and end and start > end:
            errors["availability_end"] = "Availability end must be on or after its start."

    harvest = product.get("harvest_date")
    best_before = product.get("best_before_date")
    if "harvest_date" not in errors and "best_before_date" not in errors:
        if harvest and best_before and harvest > best_before:
            errors["best_before_date"] = "Best-before date must be on or after harvest."

    organic = product.get("organic")
    problem = required_error(product, "organic", "Organic claim")
    if problem:
        errors["organic"] = problem
    elif not isinstance(organic, bool):
        errors["organic"] = "Organic claim must be the boolean true or false."
    elif organic:
        certificate = product.get("certificate_id")
        problem = required_error(product, "certificate_id", "Certificate ID")
        if problem:
            errors["certificate_id"] = f"{problem} A certificate ID is required when organic is true."
        elif not isinstance(certificate, str):
            errors["certificate_id"] = "Certificate ID must be text."

    if "allergens" in product:
        if product["allergens"] in (None, ""):
            product.pop("allergens", None)
        elif not isinstance(product["allergens"], str):
            errors["allergens"] = "Allergens must be text."

    fields = (
        "name", "description", "category", "farm_origin", "price", "quantity",
        "availability_start", "availability_end", "best_before_date",
        "harvest_date", "organic", "certificate_id", "allergens",
    )
    standardised = {k: product.get(k) for k in fields if k in product}

    return {
        "detailsValid": not errors,
        "validationErrors": errors,
        "standardisedProduct": standardised if not errors else None,
    }


def validate_stock_update(job, base_url, *, send=None):
    """Validate a full product edit submitted by a producer."""
    v = job["variables"]

    product = {
        "name": v.get("productName") or v.get("name"),
        "description": v.get("description"),
        "category": v.get("category"),
        "farm_origin": v.get("farmOrigin") or v.get("farm_origin"),
        "price": v.get("price"),
        "quantity": v.get("quantity"),
        "availability_start": v.get("availabilityStartDate"),
        "availability_end": v.get("availabilityEndDate"),
        "harvest_date": v.get("harvestDate"),
        "best_before_date": v.get("bestBeforeDate"),
        "allergens": v.get("allergens"),
        "organic": v.get("organic"),
        "certificate_id": v.get("certificateId") or v.get("certificate_id"),
    }

    result = validate_product(product)
    standardised = result.get("standardisedProduct") or {}

    payload = {
        "variables": {
            **result,
            "productName": standardised.get("name", v.get("productName", "")),
            "description": standardised.get("description"),
            "category": standardised.get("category"),
            "farmOrigin": standardised.get("farm_origin"),
            "price": standardised.get("price"),
            "quantity": standardised.get("quantity"),
            "availabilityStartDate": standardised.get("availability_start"),
            "availabilityEndDate": standardised.get("availability_end"),
            "harvestDate": standardised.get("harvest_date"),
            "bestBeforeDate": standardised.get("best_before_date"),
            "allergens": standardised.get("allergens"),
            "organic": standardised.get("organic"),
            "certificateId": standardised.get("certificate_id"),
            "validationErrorSummary": "\n".join(
                f"- {field.replace('_', ' ')}: {msg}"
                for field, msg in result["validationErrors"].items()
            ),
        }
    }

    if send:
        send(base_url, f"jobs/{job['jobKey']}/completion", payload)
    else:
        _complete(base_url, job["jobKey"], payload)


def _complete(base_url, job_key, payload):
    request = Request(
        f"{base_url.rstrip('/')}/jobs/{job_key}/completion",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        response.read()
