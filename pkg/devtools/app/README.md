# QPoint DevTools

DevTools is the network and process inspector embedded in the agent. Open **Connections** for endpoints and TLS details, **Requests** for HTTP headers and bodies, or **Processes** for container and Kubernetes metadata. Redis, MySQL, Kafka, and gRPC traffic have their own panels.

Select a row to open its details. Use the toolbar to pause incoming events for one panel or combine filters: a row must match every filter, and text comparisons ignore case. Scroll back to the top to see the latest events. The theme toggle remembers your choice; by default DevTools follows your system theme.

The URL records the active panel and selection (for example, `?tab=processes&process_id=1234`). A bookmark reopens the details if the record is still in that browser tab's session buffer. Sharing the URL does not share the captured data.

## Local development

From `pkg/devtools/app`, use npm with Node.js `^20.19.0` or `>=22.12.0`:

```sh
npm ci
npm run dev
```

Open the URL printed by Vite (usually `http://localhost:5173`). The UI reads live events from `/devtools/api/events` on the same origin and reconnects if the stream drops. To use a separate agent during development, copy `.env.example` to `.env.local`, set `VITE_SSE_ENDPOINT` to the agent's events URL, and restart Vite.

Run `npm run type-check` to check TypeScript and Vue templates. `npm run build` also type-checks and writes the production assets to `dist/`, which the Go binary embeds.
