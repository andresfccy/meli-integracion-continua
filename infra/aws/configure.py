"""Generate reviewable AWS requests; does not call AWS or create credentials."""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
root = Path(__file__).parent
account, region, name = '657507210496', 'us-east-1', 'poli-final-ci'
bucket = f'{name}-{account}'
arn = lambda service, resource: f'arn:aws:{service}:{region}:{account}:{resource}'
role = lambda suffix: f'arn:aws:iam::{account}:role/PoliCi{suffix}'
def save(file, value): (out / (file + '.json')).write_text(json.dumps(value, indent=2) + '\n')
def allow(actions, resource): return {'Effect': 'Allow', 'Action': actions, 'Resource': resource}
def policy(statements): return {'Version': '2012-10-17', 'Statement': statements}
def trust(service): return policy([{'Effect':'Allow', 'Principal':{'Service':service}, 'Action':'sts:AssumeRole'}])

build_trust = trust('codebuild.amazonaws.com')
build_trust['Statement'][0]['Condition'] = {'StringEquals': {'aws:SourceAccount': account}, 'ArnEquals': {'aws:SourceArn': arn('codebuild', 'project/' + name)}}
save('build-trust', build_trust)
save('build-policy', policy([
    allow(['logs:CreateLogStream','logs:PutLogEvents'], arn('logs', f'log-group:/aws/codebuild/{name}:*')),
    allow(['s3:PutObject'], f'arn:aws:s3:::{bucket}/artifacts/*'),
    allow(['s3:GetBucketAcl','s3:GetBucketLocation'], f'arn:aws:s3:::{bucket}')]))
save('admission-trust', trust('lambda.amazonaws.com'))
save('admission-policy', policy([
    allow(['dynamodb:UpdateItem'], arn('dynamodb', 'table/' + name + '-quota')),
    allow(['codebuild:StartBuild'], arn('codebuild', 'project/' + name))]))
save('github-trust', policy([{'Effect':'Allow', 'Principal':{'Federated':f'arn:aws:iam::{account}:oidc-provider/token.actions.githubusercontent.com'}, 'Action':'sts:AssumeRoleWithWebIdentity', 'Condition':{'StringEquals':{'token.actions.githubusercontent.com:aud':'sts.amazonaws.com','token.actions.githubusercontent.com:sub':'repo:andresfccy@5193503/meli-integracion-continua@1451913986:ref:refs/heads/feat/final-cloud-ci'}}}]))
save('github-policy', policy([
    allow(['lambda:InvokeFunction'], arn('lambda', 'function:' + name + '-admission')),
    allow(['codebuild:BatchGetBuilds','codebuild:StopBuild'], arn('codebuild','project/' + name)),
    allow(['s3:GetObject','s3:DeleteObject'], f'arn:aws:s3:::{bucket}/artifacts/*')]))
script = (root / 'build.sh').read_text()
buildspec = {'version':0.2, 'phases':{'build':{'commands':[
    "cat > /tmp/poli-build.sh <<'POLI_SCRIPT'\n" + script + '\nPOLI_SCRIPT',
    'bash /tmp/poli-build.sh > /tmp/poli-build.log 2>&1; result=$?; head -c 1048576 /tmp/poli-build.log; exit "$result"'] }}, 'artifacts':{'base-directory':'/tmp/poli-artifacts','files':['**/*']}}
save('project', {'name':name,'source':{'type':'NO_SOURCE','buildspec':json.dumps(buildspec)},'artifacts':{'type':'S3','location':bucket,'path':'artifacts','namespaceType':'BUILD_ID','name':'evidence.zip','packaging':'ZIP','encryptionDisabled':True},'environment':{'type':'LINUX_CONTAINER','image':'aws/codebuild/standard:7.0','computeType':'BUILD_GENERAL1_SMALL','privilegedMode':True},'serviceRole':role('Build'),'timeoutInMinutes':10,'queuedTimeoutInMinutes':5,'concurrentBuildLimit':1,'autoRetryLimit':0,'logsConfig':{'cloudWatchLogs':{'status':'ENABLED','groupName':'/aws/codebuild/'+name},'s3Logs':{'status':'DISABLED'}}})
# S3 always applies bucket default SSE-S3; disabling CodeBuild's extra KMS avoids a customer key.
save('public-block',dict.fromkeys(['BlockPublicAcls','IgnorePublicAcls','BlockPublicPolicy','RestrictPublicBuckets'],True))
save('encryption',{'Rules':[{'ApplyServerSideEncryptionByDefault':{'SSEAlgorithm':'AES256'}}]})
save('lifecycle',{'Rules':[{'ID':'ExpireEvidence','Status':'Enabled','Filter':{'Prefix':'artifacts/'},'Expiration':{'Days':1},'AbortIncompleteMultipartUpload':{'DaysAfterInitiation':1}}]})
save('bucket-policy', policy([{'Effect':'Deny','Principal':'*','Action':'s3:*','Resource':[f'arn:aws:s3:::{bucket}',f'arn:aws:s3:::{bucket}/*'],'Condition':{'Bool':{'aws:SecureTransport':'false'}}}]))
print(out)
