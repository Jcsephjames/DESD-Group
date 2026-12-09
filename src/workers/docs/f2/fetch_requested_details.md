
## `fetch_requested_details.py`

**Job type:** `fetch-product-details`

**Workflow:** Select a product → Fetch Requested Product Details → Edit the product

Loads the selected published listing for the producer from PostgreSQL and returns it as `currentProduct` and individual form variables. This pre-fills the editable form with the product's existing information.

The data includes the product name, description, category, farm origin, price, quantity, availability dates, harvest date, best-before date, allergens, organic status, and certificate ID. Dates use `YYYY-MM-DD`, and the price is sent as a number. Invalid IDs or missing listings raise a `ValueError`, causing the job to fail.