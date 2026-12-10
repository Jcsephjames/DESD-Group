## `validate_stock_update.py`
**Job type:** validate-stock-update

**Workflow:** Producer submits an edit (or a correction) → Validate and Standardise Details → either save the update or send the producer back to fix the problems.

This worker is the quality gate for a full product edit. It takes everything the producer just typed into the form — name, description, category, farm origin, price, quantity, both availability dates, optional harvest and best-before dates, allergens, organic flag and certificate ID — and runs the same checks we use when a brand-new product is first submitted.

It makes sure the required text fields are filled in, the price is a sensible non-negative number with at most two decimal places, and the quantity is a whole number that isn’t negative. Both availability dates must be present and the end date can’t be before the start. If the producer fills in both optional dates, the best-before date has to be on or after the harvest date. When the product is marked organic, a certificate ID is required.

Dates are gently standardised to YYYY-MM-DD and numbers are cleaned up so the later update step gets clean, consistent values. If anything fails the checks, the worker returns a clear list of field-level errors plus a short summary the correction form can show the producer. If everything looks good, it returns detailsValid = true together with a tidy standardisedProduct object ready for the database.

Nothing is written to the database here — this step only decides whether the edit is safe to apply.


