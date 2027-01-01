# Managed bug bounty workflow validation

Implementation: [/bugbounty guide](../../BUG-BOUNTY-WORKFLOW.md),
[controller](../../app/server/bugbounty/engine.py),
[scope/store](../../app/server/bugbounty/store.py),
[managed tools](../../app/server/bugbounty/tools.py), and
[checks](../../tests/test_bugbounty.py).

- The full application suite ran 189 tests successfully. Its privileged browser
  case is skipped in the default run and was executed separately with Chromium.
- Focused workflow checks cover the controller lifecycle with simulated model
  turns and mocked HTTP; native SessionRuntime agent creation, managed tool
  execution and generation-budget hooks also run with a scripted generator.
- Real Chromium uses temporary loopback-only fixture servers. Actor profiles
  remain separate, browser/HTTP cookies retain the same actor, replay starts
  clean, and out-of-scope egress is blocked. Screenshot evidence comes from
  that browser execution.
- Scope checks cover narrow selections, exclusions, CIDR exclusions, ports,
  path traversal and redirects. Resource changes invalidate review; operation
  coverage requires matching actor/method/execution evidence. Non-web package
  identifiers cannot implicitly become website targets.
- Recovery checks cover private persisted state, released process leases,
  checkpoints, independent asset blockers, human deferral, uncertain-write
  reconciliation and waiting for quota/access without spending execution time.
- Finding checks reject stale/tampered evidence and invalid report versions.
  Critic, verification, replay, judge and triage receipts gate report readiness.
  Submission and outgoing messages are absent from the managed tool pool.
- HuntDeck's supplied live OpenAPI schema was checked for report keys and
  pagination. Lifecycle tests use synthetic reports, preserve unknown amounts
  and deduplicate stale-report drafts. No real report was submitted.
- The wheel builds with the new controller package and TUI module included.
  Browser dependencies and Chromium are installed. Source lint, compilation,
  whitespace and 315 local documentation links are checked. All 194 installed
  packages pass dependency compatibility checks.

No real bounty program, external AI target or production model assessment was
started by this validation. Existing TUI/Screen sessions and service settings
were not restarted or disabled. A loaded TUI needs its next normal restart to
read the new command/controller code. Optional service adapters, dedicated
mobile/native live-replay contracts and remaining infrastructure/knowledge
extensions stay explicit in [Gaps.md](../../Gaps.md).
