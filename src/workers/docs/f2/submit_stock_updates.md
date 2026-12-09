submit_stock_updates.py

Job type: submit-stock-update

Workflow: Submit the edit or correction form -> Submit Stock / Seasonal Updates -> Validate and Standardise Details.

Checks that the form supplied `productId` and `quantity`. It then passes the full set of edit fields and the `isCorrection` flag to the next task. The validation worker checks the submitted values before the database update.

