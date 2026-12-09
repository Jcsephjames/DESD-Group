

## `fetch_product_names.py`



**Job type:** `fetch-product-names`

**Workflow:** Enter Producer ID → Fetch Product Names → Choose a Product to Edit

Loads the producer’s published products from PostgreSQL and sorts them by name, then by ID. Each option in `productOptions` shows the product name and ID.

If any products are found, the worker sets `hasPublishedProducts=true`. If the producer ID is invalid or the producer has no published products, the worker still completes the job with an empty `productOptions` list. It sets `hasPublishedProducts=false` and `productLookupError` to "No published products found for that producer ID."