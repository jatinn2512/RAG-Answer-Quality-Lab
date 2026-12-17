# Validating a request at the API boundary

## Express input constraints

Use a Pydantic model for the request body so FastAPI can parse fields before the handler runs. For a stock adjustment, declare `quantity: int = Field(gt=0)`. A request containing zero then fails validation before it can update inventory. Under FastAPI's default handling the client receives HTTP 422 and details that identify the failing input.

## Validate relationships separately

A shipment can have individually valid start and end dates in the wrong order. Check this relationship with a model validator after field parsing. In contrast, a product disappearing between validation and checkout depends on database state. Check that invariant in the operation that writes the order. Input validation alone cannot prevent a concurrent change.

## References

[Technical reference](https://fastapi.tiangolo.com/tutorial/body-fields/)
