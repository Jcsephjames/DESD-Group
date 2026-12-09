"""Submit a full product edit (stock, season and all other fields).

Handles the 'submit-stock-update' job type in the single-pool F2 process.
Passes every form variable forward so validation and the update worker
can use them.
"""

import logging

from shared.camunda import post

LOGGER = logging.getLogger(__name__)

# Fields the form may supply (all optional except productId / quantity at the form level)
PASSTHROUGH_KEYS = (
    "productId",
    "productName",
    "description",
    "category",
    "farmOrigin",
    "price",
    "quantity",
    "availabilityStartDate",
    "availabilityEndDate",
    "harvestDate",
    "bestBeforeDate",
    "allergens",
    "organic",
    "certificateId",
    "isCorrection",
)


def submit_stock_update(job, base_url, *, send=post):
    variables = dict(job.get("variables") or {})
    custom_headers = job.get("customHeaders") or {}

    product_id = variables.get("productId")
    quantity = variables.get("quantity")
    if product_id is None:
        raise ValueError("The form must supply a productId.")
    if quantity is None:
        raise ValueError("The form must supply a quantity.")

    outgoing = {key: variables.get(key) for key in PASSTHROUGH_KEYS}

    if custom_headers.get("singlePool") == "true":
        send(
            base_url,
            f"jobs/{job['jobKey']}/completion",
            {"variables": outgoing},
        )
        LOGGER.info("Submitted full product update for job %s (single-pool)", job["jobKey"])
        return

    send(
        base_url,
        f"jobs/{job['jobKey']}/completion",
        {"variables": outgoing},
    )
    LOGGER.info("Submitted full product update for job %s", job["jobKey"])
