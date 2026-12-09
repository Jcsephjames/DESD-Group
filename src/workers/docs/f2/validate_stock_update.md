validate_stock_update.py

Job type: validate-stock-update

Workflow: Submit Stock / Seasonal Updates -> Validate and Standardise Details -> save the update or request corrections.

Loads the producer's published product and uses its stored values for fields missing from the submission. Checks that stock is a whole number from 0 to 2,147,483,647 and that both dates are valid, with the end on or after the start. Converts valid dates to `YYYY-MM-DD`. Returns `detailsValid` and either `standardisedProduct` or errors for the correction form.
