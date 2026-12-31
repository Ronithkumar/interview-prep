"""Synthetic EC2/EBS incident decision fixtures; never calls AWS.
Not an EC2 status-check emulator, storage simulator, billing calculator or permission evaluator.
"""
from dataclasses import dataclass

def next_check(system, instance, attached_ebs, app):
    if system == "impaired":
        return "investigate underlying infrastructure"
    if instance == "impaired":
        return "investigate guest"
    if attached_ebs == "impaired":
        return "investigate attached storage"
    if system != "ok" or instance != "ok":
        return "insufficient evidence"
    if app is not True:
        return "investigate application and request path"
    return "verify ongoing service health"

assert next_check("impaired","ok","ok",False)=="investigate underlying infrastructure"
assert next_check("ok","impaired",None,False)=="investigate guest"
assert next_check("ok","ok","impaired",False)=="investigate attached storage"
assert next_check("ok","ok",None,False)=="investigate application and request path"
assert next_check("initializing","ok","ok",False)=="insufficient evidence"
assert next_check("ok","ok","ok",True)=="verify ongoing service health"
print("fixture 1: six health evidence classifications passed")

@dataclass(frozen=True)
class Recovery:
    volume_az: str
    target_az: str
    encrypted: bool
    key_access: bool
    writer_fenced: bool
    backup_verified: bool
def plan(r):
    if not r.backup_verified: return "blocked: unverified backup"
    if not r.writer_fenced: return "blocked: writer ownership"
    if r.encrypted and not r.key_access: return "blocked: key access"
    if r.volume_az != r.target_az: return "restore new volume in target AZ"
    return "eligible for reviewed same-AZ recovery"
base=dict(volume_az="fixture-a", target_az="fixture-a",encrypted=True,key_access=True,writer_fenced=True,backup_verified=True)
def recovery(expected, **overrides):
    result=plan(Recovery(**{**base,**overrides}))
    assert result==expected,(result,expected)
    return result
recovery("eligible for reviewed same-AZ recovery")
recovery("restore new volume in target AZ",target_az="fixture-b")
recovery("blocked: writer ownership",writer_fenced=False)
recovery("blocked: key access",key_access=False)
recovery("blocked: unverified backup",backup_verified=False)
print("fixture 2: five recovery gating checks passed")

def growth_plan(volume_gib, block_gib, fs_gib, verified=True):
    if not verified: return "stop: identify volume first"
    if volume_gib > block_gib: return "inspect provider modification and guest recognition"
    if block_gib > fs_gib: return "inspect approved partition/LVM/filesystem expansion"
    return "verify actual free blocks/inodes and app writes"
assert growth_plan(100,50,50)=="inspect provider modification and guest recognition"
assert growth_plan(100,100,50)=="inspect approved partition/LVM/filesystem expansion"
assert growth_plan(100,100,100)=="verify actual free blocks/inodes and app writes"
assert growth_plan(100,100,50,False)=="stop: identify volume first"
print("fixture 3: four storage layer checks passed")
print("pass: 15 assertions across 3 offline fixtures")
