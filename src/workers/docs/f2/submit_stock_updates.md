## `submit_stock_updates.py`
**Job type:** submit-stock-update

**Workflow:** Producer fills in (or corrects) the product edit form → Submit Stock / Seasonal Updates → hand the values to validation.

This is the lightweight “hand-off” step that sits right after the producer hits submit on the edit form. In our single-pool process it doesn’t need to publish any messages or talk to another process; it simply makes sure the essential identifiers are present and then passes every field the form collected straight through to the next task.

It checks that at least a productId and a quantity arrived (the form marks those as required). Everything else — name, description, category, price, both availability dates, optional harvest and best-before dates, allergens, organic flag, certificate ID, and the isCorrection flag — is copied forward unchanged. That way the validation worker receives a complete picture of what the producer wants to change, and the later update worker can apply it safely.

Because the process is single-pool, completing this job is enough for the flow to continue automatically to “Validate and Standardise Details”. If the producer is correcting a previous attempt, the same path is used and the isCorrection flag travels with the data so later steps know the context.