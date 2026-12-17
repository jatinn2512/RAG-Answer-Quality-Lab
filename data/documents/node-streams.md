# Backpressure in a Node.js stream

## Respect the writable buffer

A writable stream returning false from write means its buffer reached the high-water mark. The chunk has already been accepted. Pause production and wait for drain before writing more. Rewriting that chunk on drain duplicates data. Continuing to enqueue chunks can exhaust memory when a client or disk is slow.

## Pipe a large export

For a generated CSV, connect the readable, any transform, and the response destination with pipeline. Pipeline propagates backpressure across the chain and reports errors through its callback or promise. Decide how to handle a disconnected client because a failed pipeline may destroy the response stream. Measure memory with a deliberately slow destination when testing a large export.

## References

[Technical reference](https://nodejs.org/api/stream.html)
