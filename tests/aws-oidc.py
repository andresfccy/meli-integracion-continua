"""Pin the immutable subject returned by this repository's OIDC settings API."""
import json
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='poli-oidc-') as directory:
    subprocess.run(['python3', str(root / 'infra/aws/configure.py'), directory], check=True)
    document = json.loads((Path(directory) / 'github-trust.json').read_text())
statement = document['Statement'][0]
expected = 'repo:andresfccy@5193503/meli-integracion-continua@1451913986:ref:refs/heads/feat/final-cloud-ci'
assert statement['Condition']['StringEquals']['token.actions.githubusercontent.com:sub'] == expected
assert statement['Condition']['StringEquals']['token.actions.githubusercontent.com:aud'] == 'sts.amazonaws.com'
assert statement['Action'] == 'sts:AssumeRoleWithWebIdentity'
print('Immutable repository subject, exact branch and audience verified')
