# OpenTelemetry event store

Choose an example for your collector's transport: [gRPC](../../../../examples/sample-otel-grpc-eventstore.yaml), [HTTP](../../../../examples/sample-otel-http-eventstore.yaml), or [stdout](../../../../examples/sample-otel-stdout-eventstore.yaml) for local inspection. Pass the file to `qtap --config`.

In an endpoint URL, `{{ OTEL_ENDPOINT }}` expands from the agent's environment. Authentication headers use [value sources](../../../config/types.go).
