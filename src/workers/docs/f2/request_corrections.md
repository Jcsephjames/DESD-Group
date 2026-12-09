request_corrections.py

Job type: request-stock-corrections

Workflow: Validation fails -> Request Corrections -> producer corrects and resubmits the form.

Runs for the Request Corrections task in the F2 single-pool process. It joins the latest validation messages and puts them in `stockUpdateError` for the correction form. If there are no validation messages, it uses an existing update error or asks the producer to review the stock quantity and availability dates.


