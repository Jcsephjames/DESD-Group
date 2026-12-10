## `update_product_stock.py`
**Job type:** update-product-stock

**Workflow:** Details have been validated → Update Product Availability and Quantity → report success or the reason it failed.

Once the producer’s changes have passed validation, this worker writes them to the database. It updates the published listing that belongs to that producer, changing every editable field in one go: name, description, category, farm origin, price, quantity, availability window, harvest date, best-before date, allergens, organic status and certificate ID.

It prefers the clean, standardised values that came out of the validation step so we don’t accidentally store messy input. After the update it checks whether the product should currently be visible to customers: it is considered available only when the saved quantity is greater than zero and today’s date falls inside the availability dates. The result of that check is returned so later parts of the process (or the UI) can use it.

If the producer changed the organic claim or the certificate ID, the worker also sets certification_status to pending. That way the existing verification flow can re-check the new certificate before the product is treated as verified again. The whole update is atomic — if anything goes wrong (wrong producer, product no longer published, bad date order, etc.) nothing is changed and a clear error is returned.

The job finishes with stockUpdated, stockUpdateError, isAvailable, availabilityReason and certificationChanged so the rest of the workflow knows exactly what happened.