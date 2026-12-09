update_product_stock.py

Job type: update-product-stock

Workflow: Valid details -> Update Product Availability and Quantity -> return the update result.

Checks the IDs, quantity and supplied dates before updating the producer's published product in PostgreSQL. If a date is omitted, it keeps the stored date. The update only goes through if the resulting end date is on or after the start date. Returns `stockUpdated` and fills in `stockUpdateError` if the update fails validation or no row is updated.

