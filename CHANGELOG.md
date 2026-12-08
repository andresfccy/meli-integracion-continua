# Changelog

Version tags are assigned on 2026-12-08 to the verified milestones below.
Historical source dates are not publication dates. The frontend package version
is independent from these repository delivery milestones.

## 1.2.0-beta.1 — 2026-12-08

First-cloud integration milestone, not a completed final academic submission.

- Actions now reuses Jenkins build, backend/frontend tests and two-container
  HTTP/network smoke checks on push and pull request.
- Preserve isolated cleanup and downloadable evidence on failure.
- Fix invalid use of `runner.temp` in job-level environment configuration.
- Verified successful source commit: `e1c3925`.
- Failure: https://github.com/andresfccy/meli-integracion-continua/actions/runs/48161990875
- Recovery: https://github.com/andresfccy/meli-integracion-continua/actions/runs/48162417867
- Recovery job duration: 84 seconds; frontend 7 tests passed; backend tests and
  vet passed; both direct API and web proxy checks passed.
- Pending: second independent cloud CI with image publication/deployment,
  comparable measurements, current joint Jenkins demonstration and team video.

## 1.1.0 — Jenkins milestone

Source milestone: `f2756ad`, 2026-11-20. Tag assigned retrospectively on 2026-12-08.

- Isolated Jenkins controller and dedicated authenticated Docker agent.
- Shared build/test/smoke checks and automatic SCM polling.
- Historical automatic build 3 succeeded in 130.074 seconds.

## 1.0.0 — Container milestone

Source milestone: `acc916a`, 2026-11-09. Tag assigned retrospectively on 2026-12-08.

- Separate API and web containers with internal network communication.
- Health checks, non-root runtime and recorded direct/proxy HTTP verification.
