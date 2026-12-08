# Fetch the current details of a published product for the stock update form.
import json
from datetime import date
from urllib.request import Request, urlopen

import psycopg

FIELDS = (
    "name", "quantity", "availability_start", "availability_end",
)


def fetch_product_details(job, base_url, *, send=None):
    # Get the variables attached to this job from the Camunda
    variables = job["variables"]
    producer_id = variables.get("producerId")
    product_id = variables.get("productId")

    if isinstance(producer_id, str) and producer_id.isascii() and producer_id.isdecimal():
        producer_id = int(producer_id)
    if isinstance(product_id, str) and product_id.isascii() and product_id.isdecimal():
        product_id = int(product_id)

    # Check that IDs are within their ranges.
    if (type(producer_id) is not int or not 1 <= producer_id <= 2**53 - 1
            or type(product_id) is not int or not 1 <= product_id <= 2**63 - 1):
        raise ValueError("Enter valid producer and product IDs.")

    # Look up the selected published product
    with psycopg.connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {', '.join(FIELDS)} FROM products "
            "WHERE producer_id = %s AND id = %s AND publication_status = 'published'",
            (producer_id, product_id),
        )
        row = cursor.fetchone()
    if row is None:
        raise ValueError("No published product matches that producer and product ID.")

    # convert database dates to YYYY-MM-DD.
    product = {
        field: value.isoformat() if isinstance(value, date) else value
        for field, value in zip(FIELDS, row)
    }

    # update the current product details to pre-fill the update form.
    payload = {"variables": {
        "currentProduct": product,
        "productName": product["name"],
        "quantity": product["quantity"],
        "availabilityStartDate": product["availability_start"],
        "availabilityEndDate": product["availability_end"],
        "validationErrorSummary": "",
    }}

    # Complete the Camunda job and send back the values 
    path = f"jobs/{job['jobKey']}/completion"
    (send or post)(base_url, path, payload)


# Send the results to Camunda as JSON to complete this job.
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