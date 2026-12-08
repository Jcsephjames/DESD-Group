"""Request corrections for a stock or seasonal update in the F2 single-pool process."""

from shared.camunda import post

JOB_TYPE = "request-stock-corrections"


def request_corrections(job, base_url):
    if (job["type"] != JOB_TYPE or job["processDefinitionId"] != "Process_F2SinglePool"
            or job["elementId"] != "Task_RequestCorrections"):
        raise ValueError("Expected the Request Corrections task in Process_F2SinglePool.")

    variables = job["variables"]
    # Use the latest validation reasons when the producer has submitted a correction.
    errors = variables.get("validationErrors")
    if isinstance(errors, dict):
        errors = list(errors.values())
    if isinstance(errors, str):
        errors = [errors]
    reasons = []
    if isinstance(errors, list):
        reasons = [reason.strip() for reason in errors if isinstance(reason, str) and reason.strip()]

    message = "\n".join(reasons) or variables.get("stockUpdateError")
    if not isinstance(message, str) or not message.strip():
        message = "Review the stock quantity and availability dates, then resubmit."

    # Completing this job opens the correction form in the same process instance.
    post(base_url, f"jobs/{job['jobKey']}/completion", {
        "variables": {"stockUpdateError": message.strip()},
    })
