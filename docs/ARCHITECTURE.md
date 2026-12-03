# Architecture

The existing event scorer and the published dashboard are separate evidence tracks. The event scorer reads generated fixture contracts and validates alert CSVs without executing them. The browser benchmark downloads the pinned authors' measured dataset during build, computes day-level confusion matrices and a tiny stratified extract, and serves only static files. It writes no data back and has no sign-in, API keys or tracking.

```mermaid
flowchart LR
  A[Pinned CC BY-SA source archive] --> B[Verify SHA-256 and parse rows]
  B --> C[Two fixed alert rules]
  C --> D[Day-level outcomes and trace extract]
  D --> E[Browser comparison and CSV export]
  F[Generated contract fixtures] --> G[Separate local event scorer]
```
