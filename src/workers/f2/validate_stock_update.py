"""Validate submitted stock and availability changes for an F2 update."""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import json
from urllib.request import Request, urlopen


# Convert supported date formats to YYYY-MM-DD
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


# Convert the quantity to a valid whole number.
def normalize_quantity(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        return None
    try:
        number = Decimal(str(value).strip())
        if number.is_finite() and number == number.to_integral_value():
            return int(number)
    except (InvalidOperation, ValueError):
        pass
    return None


def validate_stock_update(job, base_url, *, send=None):
    variables = job["variables"]

    quantity = normalize_quantity(variables.get("quantity"))
    availability_start = normalize_date(variables.get("availabilityStartDate"))
    availability_end = normalize_date(variables.get("availabilityEndDate"))

    # the changed product values 
    product = {
        "quantity": quantity,
        "availability_start": availability_start,
        "availability_end": availability_end,
    }

    # validate 
    errors = {}
    if quantity is None:
        errors["quantity"] = "Quantity must be a whole number."
    elif not 0 <= quantity <= 2147483647:
        errors["quantity"] = "Quantity must be between 0 and 2147483647."

    if availability_start is None:
        errors["availability_start"] = "Enter a valid availability start date."
    if availability_end is None:
        errors["availability_end"] = "Enter a valid availability end date."
    if (availability_start is not None
            and availability_end is not None
            and availability_start > availability_end):
        errors["availability_end"] = "Availability end must be on or after its start."

    # Prepare the result to send back, including a summary of any validation errors.
    result = {
        "detailsValid": not errors,
        "validationErrors": errors,
        "standardisedProduct": product if not errors else None,
    }
    payload = {"variables": {
        **result,
        "productName": variables.get("productName", ""),
        "quantity": quantity,
        "availabilityStartDate": availability_start,
        "availabilityEndDate": availability_end,
        "validationErrorSummary": "\n".join(
            f"- {field.replace('_', ' ')}: {message}" for field, message in errors.items()),
    }}

    if send:
        send(base_url, f"jobs/{job['jobKey']}/completion", payload)
    else:
        _complete_stock_validation(base_url, job["jobKey"], payload)


# Send the results to complete this job.
def _complete_stock_validation(base_url, job_key, payload):
    request = Request(
        f"{base_url.rstrip('/')}/jobs/{job_key}/completion",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        response.read()