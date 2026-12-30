# Container discovery

Import `github.com/qpoint-io/qtap/pkg/container` to discover Docker and containerd
containers, look up cached metadata by ID, and enrich pod metadata through CRI.
The package can run without QTap telemetry. It shares QTap's [Go module](../../go.mod).

## Use without telemetry

See the [compilable examples](example_test.go) for complete imports and explicit
handling of a missing container. Lookup accepts a full or 12-character ID and
returns `nil` when the container has not been discovered. Treat returned records
and their maps as read-only.

Supply a non-nil Zap logger; `zap.NewNop()` disables logging. The three endpoint
arguments are Docker, containerd, and CRI, in that order. Empty endpoints retain
automatic runtime probing and Docker's environment configuration. The process
needs permission to access the runtime sockets, including host sockets when it
runs inside a container. CRI enriches discovered containers; it is not a separate
container discovery backend.

Construction probes runtimes and logs skipped integrations. Starting a manager
with no connected runtimes can succeed with an empty cache. Keep the startup
context alive for ongoing event watching. Context cancellation signals watchers
to stop, but there is currently no manager-wide close or wait operation, and
construction and pod enrichment do not consistently use that context.

## Optional reporting

`Started` reports newly cached containers, including initial discovery. Cache
updates do not emit another start. `Stopped` reports removal of a cached
container. `Restarted` reports the existing Docker restart notifications;
containerd does not emit restart notifications. Runtime names are `docker` and
`containerd`. These are reporting events, not an authoritative lifecycle stream.

Handlers run synchronously after cache locks are released. A handler can look up
a container: starts see the inserted record and stops see its removal. Handlers
must return promptly, treat records as read-only, and allow concurrent calls from
different runtime accessors. Nil handlers are ignored. There is no event queue or
delivery guarantee.

## Constructor migration

`NewManager`, `NewDockerAccessor`, and `NewContainerdAccessor` now require a final
`Callbacks` argument. Append `container.Callbacks{}` for discovery without
reporting. Lookup and metadata APIs are unchanged.
