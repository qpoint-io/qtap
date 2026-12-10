# Node.js TLS compatibility

[Version selection and layouts](symaddr.go) and their [boundary tests](symaddr_test.go) are the references for supported versions. A newer binary selecting an older layout does not establish ABI compatibility. When investigating a version mismatch, verify against debug information for the same Node.js build; layouts can change in a minor release.
