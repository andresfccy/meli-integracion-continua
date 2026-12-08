"""Public mirror references must preserve the reviewed immutable image bytes."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pins = {
    'golang': '87c65a688975c0b1d4585d204874c45ca78354670e3a5f11368c5a492303d696',
    'alpine': '469c9ea410b9215eaee7976ba6c0639039b444be8e5d638f7abbada189971eb2',
    'node': 'a34ab6d7f6f4813f4d0c5469d74685604b962fbdbf5793a7bc7b4998ecb867c8',
    'nginx': '583b7f2fce1cdb8da5ad5c39ebd3c33b98b87d493190e548bdee1fa8c619c311',
}
for file in ['backend/Dockerfile', 'frontend/Dockerfile', 'infra/ci/backend.Dockerfile', 'infra/ci/frontend.Dockerfile']:
    for line in (root / file).read_text().splitlines():
        if line.startswith('FROM '):
            image = line.split()[1]
            assert image.startswith('public.ecr.aws/docker/library/'), (file, image)
            assert image.split('@sha256:')[1] == pins[image.split('/')[-1].split(':')[0]]
print('All six base references preserve verified immutable digests on the public mirror')
