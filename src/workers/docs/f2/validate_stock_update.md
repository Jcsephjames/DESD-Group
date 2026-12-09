validate_stock_update.py

Job type: validate-stock-update

Workflow: Submit Stock / Seasonal Updates -> Validate and Standardise Details -> save the update or request corrections.

Checks the full product edit. The name, description, category and farm origin must be filled in. Price must be non-negative with up to two decimal places, and quantity must be a non-negative whole number. Both availability dates are required, with the end on or after the start. When both optional dates are entered, best-before must be on or after harvest. Organic products need a certificate ID. Returns `detailsValid` and either `standardisedProduct` with dates in `YYYY-MM-DD` or field errors and a summary for the correction form.


