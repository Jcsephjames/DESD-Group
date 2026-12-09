fetch_requested_details.py

Job type: fetch-product-details

Workflow: Select a product -> Fetch Requested Product Details -> pre-fill the edit form.

Loads the selected published listing for the producer and returns it as `currentProduct` and individual form variables. This covers the product name, description, category, farm origin, price, quantity, availability dates, harvest and best-before dates, allergens, organic status and certificate ID. Dates use `YYYY-MM-DD` and the price is sent as text with two decimal places. An invalid ID or a missing listing fails the job.

