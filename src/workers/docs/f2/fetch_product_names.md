fetch_product_names.py

Job type: fetch-product-names

Workflow: Enter Producer ID -> Fetch Product Names -> choose a product to edit.

Loads the producer's published products from PostgreSQL and sorts them by name. Each option in `productOptions` shows the name and ID and passes the ID as text. An invalid producer ID or an empty result gives an empty list, sets `hasPublishedProducts` to false and fills in `productLookupError`.


