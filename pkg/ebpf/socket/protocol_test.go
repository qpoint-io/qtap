package socket

import (
	"os"
	"regexp"
	"strings"
	"testing"
)

func TestKernelProtocolMapping(t *testing.T) {
	header, err := os.ReadFile("../../../bpf/tap/tap.bpf.h")
	if err != nil {
		t.Fatal(err)
	}
	comments := regexp.MustCompile(`(?s:/\*.*?\*/)|//[^\n]*`)
	enum := regexp.MustCompile(`\benum\s+PROTOCOL\s*\{([^}]*)\}`)
	match := enum.FindStringSubmatch(comments.ReplaceAllString(string(header), " "))
	if match == nil {
		t.Fatal("enum PROTOCOL missing from tap.bpf.h")
	}

	// The C enum uses implicit consecutive IDs. Reject other declarations
	// rather than silently treating an explicit assignment as an ordinal.
	body := strings.TrimSuffix(strings.TrimSpace(match[1]), ",")
	members := strings.Split(body, ",")
	memberName := regexp.MustCompile(`^P_([A-Z][A-Z0-9_]*)$`)
	for id, member := range members {
		parts := memberName.FindStringSubmatch(strings.TrimSpace(member))
		if parts == nil {
			t.Fatalf("unexpected enum PROTOCOL member %q", member)
		}
		name := parts[1]
		event := socketProtoEvent{Protocol: Protocol(id)}
		if got := event.Protocol.String(); got != name {
			t.Errorf("kernel ID %d (P_%s): Go socket label is %q", id, name, got)
		}
		if got := event.buildConnectionProtocolEvent().Protocol; string(got) != strings.ToLower(name) {
			t.Errorf("kernel ID %d (P_%s): connection label is %q", id, name, got)
		}
	}

	// gRPC is classified in userspace and follows the shared IDs in Go.
	if int(Protocol_GRPC) != len(members) {
		t.Errorf("Go protocol IDs before gRPC: %d; kernel enum members: %d", int(Protocol_GRPC), len(members))
	}
}
