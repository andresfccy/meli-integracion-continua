# GitHub Actions verification

The workflow runs on every push, pull request and manual dispatch. It reuses
`scripts/ci.sh build`, `test` and `smoke`, the same checks as Jenkins. The test
stage runs backend unit tests and vet, frontend tests and a production build.
The smoke stage checks direct API and web-proxy responses, health and network
membership for both containers.

Each run uses an isolated `meli-check-gh-<run>-<attempt>` Compose project and
random host ports. Cleanup runs after failures as well as successful checks.
Build, test and smoke logs are retained as a workflow artifact for 30 days.
The job is limited to 25 minutes and has read-only repository permissions.
It does not publish images or use cloud credentials.

Local provider wiring check: `ruby tests/actions-contract.rb`.
Shared behavior regression check: `sh tests/ci-contract.sh`.
A passing configuration check is not evidence of a real cloud run; use the
run URL, commit SHA, conclusion, measured duration and downloaded logs in the
academic report. Image publication by a second CI provider remains separate.
