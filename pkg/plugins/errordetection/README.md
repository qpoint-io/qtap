# Error detection

Configure `detect_errors` in a stack. For example, to report HTTP 500 responses:

```yaml
- type: detect_errors
  config:
    rules:
      - name: Internal server error
        trigger_status_codes: ["500"]
        report_as_issue: true
```

See [`Rule`](model.go) for supported matchers and recording options. Configure destinations through the event and object stores.
