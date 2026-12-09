update_product_stock.py

Job type: update-product-stock

Workflow: Valid details -> Update Product Availability and Quantity -> report the result.

Saves the full edit to the producer's published listing in PostgreSQL, using the standardised values when available. The listing is available when the saved quantity is above zero and today's date falls within the saved availability dates. A change to the organic claim or certificate ID sets certification to pending. Returns `stockUpdated`, `stockUpdateError`, `isAvailable`, `availabilityReason` and `certificationChanged`.


