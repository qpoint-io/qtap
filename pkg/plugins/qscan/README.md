# Qscan

Qscan sends sampled transactions to the configured object store as scan inputs. An HTTP scan input may contain request and response headers and bodies. `record_document` and the per-entity `record_value` settings are passed on to the scan processor; setting them to `false` does **not** redact the input or disable its submission.

See [`QscanConfig`](qscan_plugin.go) for sampling and monitor options and [`HTTPTransactionRequest`](model.go) for the artifact schema.
