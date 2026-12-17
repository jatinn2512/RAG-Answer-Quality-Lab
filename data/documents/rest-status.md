# Reporting asynchronous work to a client

## Separate acceptance from completion

An export may take longer than an HTTP request should stay open. Respond with 202 Accepted once the server has accepted the work for processing. Include the job ID and a status resource where the client can observe progress. Acceptance alone makes no promise that the export will succeed.

## Expose the outcome

For example, POST /exports can create job e17 and return /exports/e17 as the monitor URL. A GET there can return queued, running, succeeded, or failed. Store a result link when the file becomes available and an actionable message on failure. A client that treats the initial 202 response as a download URL has skipped the job's completion step.

## References

[Technical reference](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3)
