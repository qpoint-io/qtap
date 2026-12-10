# Protocol support

A protocol label means qtap identified the connection. It does not guarantee
that qtap parsed any messages. MongoDB, for example, is detection-only. The
[stream factory](../pkg/stream/factory.go) determines whether a connection gets
a parser, taking the protocol and configured stack or DNS manager into account.

Encrypted connections also depend on the client’s TLS implementation: a parser
can handle the application protocol only when plaintext is available.

The [kernel protocol IDs](../bpf/tap/tap.bpf.h) are numeric values carried in
socket events. Go must decode each value as the same protocol. gRPC is a
userspace classification made by the [HTTP/2 parser](../pkg/stream/protocols/http2/stream.go);
it has no kernel ID. Run `go test ./pkg/ebpf/socket -run TestKernelProtocolMapping`
to check the shared IDs and their connection labels.

For end-to-end verification on a Linux host, run the [protocol smoke checks](../apps/SMOKE_TEST.md).
