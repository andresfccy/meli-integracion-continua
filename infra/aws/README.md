# Poligran AWS CI

This is the second CI execution engine, alongside GitHub Actions and Jenkins.
AWS CodeBuild builds both images and runs the same `scripts/ci.sh` build, test,
and smoke commands. Actions only dispatches, waits, downloads those exact tested
images and publishes them to GHCR. Registry credentials never enter AWS.

## Identities

- `poli-ci`: temporary `PoliCiOperator` role credentials sourced from the existing
  `default` deployer profile; no static keys, IAM mutation or direct build start.
- `poli-ci-bootstrap`: temporary administrator login for initial provisioning only.
- `PoliCiGitHub`: GitHub OIDC restricted to this repository's `feat/final-cloud-ci`.
- `PoliCiBuild`: isolated build logs and private artifact writes.
- `PoliCiAdmission`: atomically reserves a lifetime slot then starts the fixed project.

## Cost controls

Twenty attempts total, including failures, with no automatic reset/refund.
Each build uses small on-demand Linux compute, a ten-minute timeout, concurrency
one, no retries, no VPC/NAT, and no persistent compute. The base compute allowance
is approximately USD1 at USD0.005/minute; storage, transfer and request charges
are additional. The authorization ceiling is USD10, not a promise that AWS has a
hard account-wide billing cap. Artifacts expire after one day, each image archive
is limited to 256MiB, and logs have short retention. Do not increase the allowance
without renewed spending authorization. Existing unrelated AWS charges are not
part of this integration's estimate.

## Configuration and verification

`python3 infra/aws/configure.py /tmp/poli-aws-config-<unique>` generates reviewable
AWS request documents without calling AWS. Provision with an authorized bootstrap
identity; never run provisioning from the runtime operator role. Existing resources
must be inspected instead of overwritten. The counter must never be reset on deploy.

`PYTHONDONTWRITEBYTECODE=1 python3 tests/aws-admission.py` tests validation, admission
ordering, exhaustion, and conservative failure accounting. The full proof additionally
requires a real successful CodeBuild run and GHCR image digests; local tests alone
are not a cloud success claim.

Sources: [CodeBuild pricing](https://aws.amazon.com/codebuild/pricing/),
[IAM resource types](https://docs.aws.amazon.com/service-authorization/latest/reference/list_codebuild.html),
[role profiles](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-role.html).

## Immutable OIDC subject

The repository API reports `use_immutable_subject: true`. Trust includes owner
ID `5193503` and repository ID `1451913986`, plus the exact branch and audience.
The legacy name-only subject failed at runtime before any AWS build was started.
`python3 tests/aws-oidc.py` pins this observed format. Do not weaken trust with
wildcards or disable immutable subjects. See [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc).

Docker Hub returned HTTP429 from an AWS runner. The six base references now use
Docker official images on ECR Public with byte-identical manifest digests; no
versions changed. `python3 tests/base-images.py` guards this invariant.
