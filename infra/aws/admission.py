"""Reserve a nonrenewing build allowance before starting the fixed CI project."""
import re
import boto3

counter = boto3.client('dynamodb')
builds = boto3.client('codebuild')


def handler(event, context):
    if (not isinstance(event, dict) or set(event) != {'commit', 'run'}
            or not re.fullmatch(r'[0-9a-f]{40}', str(event['commit']))
            or not re.fullmatch(r'[0-9]{1,20}-[0-9]{1,3}', str(event['run']))):
        raise ValueError('Expected a commit SHA and numeric run-attempt; overrides are forbidden.')
    counter.update_item(
        TableName='poli-final-ci-quota', Key={'id': {'S': 'lifetime'}},
        UpdateExpression='ADD used :one',
        ConditionExpression='attribute_not_exists(used) OR used < :limit',
        ExpressionAttributeValues={':one': {'N': '1'}, ':limit': {'N': '20'}})
    result = builds.start_build(
        projectName='poli-final-ci', idempotencyToken=event['run'],
        environmentVariablesOverride=[{'name': 'COMMIT_SHA', 'value': event['commit'], 'type': 'PLAINTEXT'}])
    return {'id': result['build']['id']}
