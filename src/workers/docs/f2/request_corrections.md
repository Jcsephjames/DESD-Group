## `request_corrections.py`

**Job type:** `request-stock-corrections`

**Workflow:** Failed validation → Request Corrections → Producer corrects and resubmits the update → Validation runs again

Checks that the job type, process ID and task ID match the Request Corrections task in the F2 single-pool process. If any of them is incorrect, the worker raises a `ValueError`.

The worker takes the latest reasons from `validationErrors` and puts each reason on a separate line. If there are no usable reasons, it uses the existing `stockUpdateError`. If neither provides a usable message, it uses "Review the stock quantity and availability dates, then resubmit."

The worker completes the job with the message in `stockUpdateError`. The correction form then opens in the same process instance so the producer can see what needs correcting.