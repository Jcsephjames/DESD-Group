"""Load a producer's published listings for the F2 product selector."""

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


def fetch_product_names(job, base_url):
    producer_id = job["variables"].get("producerId")
    options = []
    if type(producer_id) is int and 1 <= producer_id <= 2**53 - 1:
        with psycopg.connect() as connection, connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name
                FROM products
                WHERE producer_id = %s AND publication_status = 'published'
                ORDER BY name, id
                """,
                (producer_id,),
            )
            options = [
                {"label": f"{name} (#{product_id})", "value": str(product_id)}
                for product_id, name in cursor
            ]

    post(base_url, f"jobs/{job['jobKey']}/completion", {
        "variables": {
            "productOptions": options,
            "hasPublishedProducts": bool(options),
            "productLookupError": "" if options else "No published products found for that producer ID.",
        },
    })
