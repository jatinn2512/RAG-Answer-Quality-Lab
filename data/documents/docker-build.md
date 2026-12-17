# Separating build tools from a runtime image

## Copy only the runtime artifact

In a multi-stage Dockerfile the builder stage installs the compiler and builds the application. The final stage starts from a fresh runtime base and copies selected output from the builder using COPY --from. Tools in the builder do not enter the final image unless copied or reinstalled there.

## Match runtime dependencies

Suppose a builder produces a compiled service in /out/service. Copy that file into the runtime stage and set its entry point. A dynamically linked binary still needs a compatible loader and shared libraries. A successful compile alone does not prove that the final image starts. Run a startup check against the final stage to catch missing runtime dependencies.

## References

[Technical reference](https://docs.docker.com/build/building/multi-stage/)
