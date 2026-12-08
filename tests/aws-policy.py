"""Keep service-specific ARN corrections from altering unrelated resources."""
import json
from pathlib import Path

policy = json.loads((Path(__file__).resolve().parents[1] / 'infra/aws/operator-policy.json').read_text())
resources = {action: statement['Resource'] for statement in policy['Statement'] for action in statement['Action']}
assert resources['logs:GetLogEvents'] == 'arn:aws:logs:us-east-1:657507210496:log-group:/aws/codebuild/poli-final-ci:*'
assert resources['logs:FilterLogEvents'] == resources['logs:GetLogEvents']
for action in ['codebuild:BatchGetBuilds', 'codebuild:StopBuild']:
    assert resources[action] == 'arn:aws:codebuild:us-east-1:657507210496:project/poli-final-ci'
assert not any(action.startswith('iam:') or action == 'codebuild:StartBuild' for action in resources)
print('Scoped IAM resource regression checks passed')
