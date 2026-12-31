"""Synthetic IAM decision exercises. Offline teaching model, not AWS policy simulator.

Scope: authenticated IAM role session, same-account normal identity-derived grant;
simple explicitly chosen same-account direct-session resource grant; simple cross-
account resource access. Flags summarize already evaluated policy statements.
No service-specific checks, real IAM context, anonymous/root requests, grants,
exceptions beyond these fixtures, or live AWS calls. Never use output to authorize
production access.
"""
from dataclasses import dataclass
from fnmatch import fnmatchcase

@dataclass(frozen=True)
class Facts:
    same_account: bool = True
    identity_allow: bool = True
    resource_allow: bool = False
    direct_session_resource_grant: bool = False
    boundary_allow: bool = True
    session_allow: bool = True
    organization_allow: bool = True
    explicit_deny: bool = False

def model(f):
    if f.explicit_deny or not f.organization_allow:
        return "deny"
    if f.same_account and f.resource_allow and f.direct_session_resource_grant:
        return "allow"  # narrowly defined same-account case in AWS IAM docs
    if not (f.boundary_allow and f.session_allow):
        return "deny"
    if f.same_account:
        return "allow" if f.identity_allow or f.resource_allow else "deny"
    return "allow" if f.identity_allow and f.resource_allow else "deny"

fixtures = [
    ("identity allow", Facts(), "allow"),
    ("no grant", Facts(identity_allow=False), "deny"),
    ("boundary is not grant", Facts(identity_allow=False, boundary_allow=True), "deny"),
    ("explicit deny wins", Facts(explicit_deny=True, resource_allow=True), "deny"),
    ("organization excludes", Facts(organization_allow=False), "deny"),
    ("identity grant exceeds boundary", Facts(boundary_allow=False), "deny"),
    ("session restriction", Facts(session_allow=False), "deny"),
    ("direct session grant", Facts(identity_allow=False, resource_allow=True, direct_session_resource_grant=True, boundary_allow=False, session_allow=False), "allow"),
    ("direct session explicit deny", Facts(identity_allow=False, resource_allow=True, direct_session_resource_grant=True, boundary_allow=False, explicit_deny=True), "deny"),
    ("grant to role instead of session", Facts(identity_allow=False, resource_allow=True, boundary_allow=False), "deny"),
    ("cross account only source allows", Facts(same_account=False, resource_allow=False), "deny"),
    ("cross account only destination allows", Facts(same_account=False, resource_allow=True, identity_allow=False), "deny"),
    ("cross account both allow", Facts(same_account=False, resource_allow=True), "allow"),
]
for name, f, expected in fixtures:
    actual = model(f)
    assert actual == expected, (name, actual, expected)
    print(f"{name}: {actual}")

# Independent simple matching drill. Illustrative exact action and ARN pattern,
# no Resource/NotResource/conditions/authorization-engine emulation.
def matches(action, arn):
    scope = {
        "s3:ListBucket": "arn:aws:s3:::fictional-artifacts-000",
        "s3:GetObject": "arn:aws:s3:::fictional-artifacts-000/demo/*"
    }
    return action in scope and fnmatchcase(arn, scope[action])
for action, arn, expected in [
    ("s3:ListBucket", "arn:aws:s3:::fictional-artifacts-000", True),
    ("s3:ListBucket", "arn:aws:s3:::fictional-artifacts-000/demo/file.jar", False),
    ("s3:GetObject", "arn:aws:s3:::fictional-artifacts-000/demo/file.jar", True),
    ("s3:GetObject", "arn:aws:s3:::fictional-artifacts-000/private/file.jar", False),
    ("s3:DeleteObject", "arn:aws:s3:::fictional-artifacts-000/demo/file.jar", False),
]:
    assert matches(action, arn) == expected
    print(f"{action} scope check: {expected}")
print("18 synthetic checks passed; no AWS calls made")
