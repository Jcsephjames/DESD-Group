fetch_product_names.py

Job type: fetch-product-names

Workflow: producer enters their ID -> fetch product names -> select a product if any are found.

Looks up the producer's published products in PostgreSQL and returns them in `productOptions`. Each option shows the product name and ID. If the ID is invalid or there are no published products, it returns an empty list, sets `hasPublishedProducts` to false and fills in `productLookupError`.


