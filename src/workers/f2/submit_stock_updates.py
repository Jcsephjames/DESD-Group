import logging

from shared.camunda import post

LOGGER = logging.getLogger(__name__)


def submit_stock_update(job, base_url, *, send=post):

    variables = dict(job.get("variables") or {})
    custom_headers = job.get("customHeaders") or {}

    # Basic presence checks so later tasks receive usable values.
    product_id = variables.get("productId")
    quantity = variables.get("quantity")
    if product_id is None:
        raise ValueError("The form must supply a productId.")
    if quantity is None:
        raise ValueError("The form must supply a quantity.")

    # Single-pool processes continue via sequence flow; no message is published.
    if custom_headers.get("singlePool") == "true":
        send(
            base_url,
            f"jobs/{job['jobKey']}/completion",
            {
                "variables": {
                    "productId": product_id,
                    "quantity": quantity,
                    "availabilityStartDate": variables.get("availabilityStartDate"),
                    "availabilityEndDate": variables.get("availabilityEndDate"),
                    "isCorrection": variables.get("isCorrection", False),
                }
            },
        )
        LOGGER.info("Submitted stock/seasonal update for job %s (single-pool)", job["jobKey"])
        return

    # Fallback for any non-single-pool variant: still complete the job
    # so the process is not left hanging. Extend here if a message-based
    # correlation is later added.
    send(
        base_url,
        f"jobs/{job['jobKey']}/completion",
        {
            "variables": {
                "productId": product_id,
                "quantity": quantity,
                "availabilityStartDate": variables.get("availabilityStartDate"),
                "availabilityEndDate": variables.get("availabilityEndDate"),
            }
        },
    )
    LOGGER.info("Submitted stock/seasonal update for job %s", job["jobKey"])