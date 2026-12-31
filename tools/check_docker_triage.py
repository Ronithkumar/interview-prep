"""Synthetic Docker incident interpretation fixture; no Docker API or real workload calls."""
import shutil

def termination(state):
    if state['OOMKilled']:
        return 'OOM evidence present; correlate time and limits'
    if state['ExitCode'] == 137:
        return 'SIGKILL-style exit; cause unconfirmed'
    if state['ExitCode'] == 0:
        return 'normal exit; compare expected service lifecycle'
    return 'nonzero exit; examine bounded logs and startup config'

def release_match(actual, expected):
    # Compare manifest identity supplied by trusted deployment/registry evidence, not local image ID.
    return 'expected artifact' if actual == expected else 'artifact mismatch'

def storage_match(mounts, path, volume_id):
    exact=[m for m in mounts if m['Destination'] == path]
    if len(exact) != 1:
        return 'expected mount missing or ambiguous'
    m=exact[0]
    if m['Type'] != 'volume' or m.get('Name') != volume_id:
        return 'unexpected dataset; pause risky writes'
    return 'expected volume name; still verify content'

def published_route(ports, target):
    bindings=ports.get(target) or []
    if not bindings:
        return 'no published mapping for target'
    if all(b['HostIp'] in ('127.0.0.1','::1') for b in bindings):
        return 'host loopback only; verify platform and listener'
    return 'non-loopback mapping; verify policy and listener'

fixtures=[
    (termination({'OOMKilled':True,'ExitCode':137}),'OOM evidence present; correlate time and limits'),
    (termination({'OOMKilled':False,'ExitCode':137}),'SIGKILL-style exit; cause unconfirmed'),
    (termination({'OOMKilled':False,'ExitCode':0}),'normal exit; compare expected service lifecycle'),
    (termination({'OOMKilled':False,'ExitCode':1}),'nonzero exit; examine bounded logs and startup config'),
    (release_match('sha256:fixture-new','sha256:fixture-new'),'expected artifact'),
    (release_match('sha256:fixture-old','sha256:fixture-new'),'artifact mismatch'),
    (storage_match([], '/data','approved-db'),'expected mount missing or ambiguous'),
    (storage_match([{'Type':'volume','Name':'fresh-db','Destination':'/data'}], '/data','approved-db'),'unexpected dataset; pause risky writes'),
    (storage_match([{'Type':'volume','Name':'approved-db','Destination':'/data'}], '/data','approved-db'),'expected volume name; still verify content'),
    (storage_match([{'Type':'bind','Source':'/somewhere','Destination':'/data'}], '/data','approved-db'),'unexpected dataset; pause risky writes'),
    (published_route({'8080/tcp':None}, '8080/tcp'),'no published mapping for target'),
    (published_route({'8080/tcp':[{'HostIp':'127.0.0.1','HostPort':'18080'}]}, '8080/tcp'),'host loopback only; verify platform and listener'),
    (published_route({'8080/tcp':[{'HostIp':'0.0.0.0','HostPort':'18080'}]}, '8080/tcp'),'non-loopback mapping; verify policy and listener')
]
for i,(got, expected) in enumerate(fixtures,1):
    assert got==expected,(got,expected)
    print(f'{i:02}: {got}')
print('13 synthetic assertions passed.')
print('Docker CLI:', 'present (not invoked)' if shutil.which('docker') else 'not installed; live Engine/BuildKit/Compose labs skipped')
