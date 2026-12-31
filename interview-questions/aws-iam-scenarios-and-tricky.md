# AWS IAM · 38 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-iam.md) · [Concepts](aws-iam.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Caller identity, policy decisions and resource access](#topic-1) · 20 questions · [Scenarios](#iam401) / [Tricky questions](#iam501)
- [2. Assumption, temporary credentials and workload trust](#topic-2) · 15 questions · [Scenarios](#iam403) / [Tricky questions](#iam507)
- [3. Access governance and compromise response](#topic-3) · 3 questions · [Scenarios](#iam410) / [Tricky questions](#iam515)

<a name="topic-1"></a>
## 1. Caller identity, policy decisions and resource access

**Scenarios**

<a name="iam401"></a>
### 1. A Jenkins deployment gets AccessDenied. What next?

**Situation and task**

Pause deployment. Record actual caller, failed API action, resource ARN, request ID and conditions; compare intended release role.

**Action**

I’d capture the actual caller, action, resource ARN, request ID and conditions. I’d compare with the intended release role and correct the specific missing grant or condition through review. Check role trust if assumption failed; trace identity, resource, session, boundary and organization policies if the operation failed after assumption.

**Result to verify**

I’d repeat the required operation in a test scope and confirm an unrelated operation remains denied. I’d add policy regression tests.

**Rollback boundary**

I’d revert the policy revision if unrelated resources become accessible and keep the deploy paused.

**Follow-up — Would an admin policy identify the exact missing permission?**

No. It broadens exposure and explicit denies may still apply.

**Prevent recurrence**

Use scoped release roles and negative preflight tests; never substitute administrator credentials.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam401)

*References:* P0 · Original scenario · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam402"></a>
### 2. An EC2 application cannot access S3, although a role appears attached. What do you check?

**Situation and task**

Identify failed action and target ARN; determine whether application uses intended profile credentials.

**Action**

Inspect instance profile association and role permissions. Check identity in the same runtime context and credential provider order. Then review relevant bucket, S3 action/resource, KMS and endpoint restrictions. Restore intended provider or narrowly change the policy only after proof.

**Result to verify**

Approved test operation succeeds using expected role; unrelated object access denied.

**Rollback boundary**

Undo incorrect provider/policy change; don't install static keys as a workaround.

**Follow-up — Does an attached role prove the application uses it?**

No. An earlier credential source may take precedence.

**Prevent recurrence**

Use SDK credential provider, validate identity before work, monitor credential expiry.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam402)

*References:* P0 · Original scenario · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [id_roles_use_switch role ec2_instance profiles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2_instance-profiles.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html)

<a name="iam404"></a>
### 3. S3 ListBucket works, but GetObject on the expected object fails. What next?

**Situation and task**

Identify exact object key, encryption type, principal and error; note bucket/prefix constraints.

**Action**

Separate list and object-read permissions, confirm s3:GetObject on actual object ARN. Check resource policy and KMS decrypt authorization for SSE-KMS when applicable, endpoint or ownership restrictions as relevant. Add only approved permissions after review.

**Result to verify**

Expected test object can be read; unrelated prefix and key denied.

**Rollback boundary**

Remove grant if unrelated objects become accessible.

**Follow-up — Does listing authorize reading?**

No. They are separate operations.

**Prevent recurrence**

Test list and object privileges independently and preserve encryption constraints.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam404)

*References:* P0 · Original scenario · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam405"></a>
### 4. A policy allows an action, but an organization SCP still blocks it. How do you respond?

**Situation and task**

Identify caller, member account, action and organization policy path.

**Action**

Inspect approved SCP hierarchy and any relevant RCP, boundary and identity permissions. Determine whether denial is an intended organization control. Coordinate with security owner on a minimal reviewed policy revision only if business use is approved.

**Result to verify**

Expected operation works only in approved test account/role, prohibited operations remain denied.

**Rollback boundary**

Restore previous guardrail if scope grows beyond intended workloads.

**Follow-up — Can AdministratorAccess override an applicable SCP deny?**

No.

**Prevent recurrence**

Track policy ownership, version and test organizational controls in sandbox OU.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam405)

*References:* P0 · Original scenario · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

<a name="iam406"></a>
### 5. A role can read a resource but not after session-policy narrowing. What do you inspect?

**Situation and task**

Compare role, session creation parameters, action and resource before and after.

**Action**

Inspect session policy intersection with role identity grants, boundaries and resource policy principal form. If necessary operation excluded, propose narrow approved scope rather than removing entire constraint. Test using new session in designated environment.

**Result to verify**

Expected new session reads intended resource; unrelated access remains denied.

**Rollback boundary**

Restore previous constrained session settings if unrelated access expands.

**Follow-up — Can a session policy add identity permission absent from role?**

No.

**Prevent recurrence**

Validate session templates and record intended scope.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam406)

*References:* P0 · Original scenario · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

<a name="iam412"></a>
### 6. An assumed role can delete an object even though its permissions boundary does not allow DeleteObject. How do you investigate?

**Situation and task**

Verify actual session ARN, account, resource policy principal and action; block destructive operations during review.

**Action**

Check if same-account resource policy directly grants the session principal rather than role ARN. Review AWS evaluation exception, explicit denies, boundary, session and org policies. Narrow the unintended grant or apply the appropriate reviewed denial control instead of treating the boundary as universally limiting every resource grant.

**Result to verify**

Sandbox decision checks show unauthorized delete denied and intended read works.

**Rollback boundary**

Revert policy changes if legitimate access breaks; preserve approved safeguards.

**Follow-up — Is missing identity Allow enough to deny every direct same-account resource grant?**

No. Principal and grant type matter.

**Prevent recurrence**

Use deliberate principal selection, boundary-aware tests and explicit guardrails for sensitive resources.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam412)

*References:* P0 · Original scenario · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

<a name="iam413"></a>
### 7. A newly attached IAM policy appears ineffective just after deployment. What next?

**Situation and task**

Compare policy-update time with failure; establish intended caller and configured state.

**Action**

Confirm actual identity, attachment, default managed version, resource and conditions. If evidence supports propagation delay, retry only safe read/idempotent action within bounded backoff. If failure persists, diagnose matching policies and service-specific authorization; don't repeatedly widen permissions.

**Result to verify**

Required safe test works under correct session, negative test denied, approved revision documented.

**Rollback boundary**

Revert any unintended broad changes and pause deployment until evidence clear.

**Follow-up — Is every immediate denial after update evidence of eventual consistency?**

No.

**Prevent recurrence**

Preflight permission checks and bounded propagation-aware retries.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam413)

*References:* P0 · Original scenario · [troubleshoot](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="iam415"></a>
### 8. A KMS-encrypted artifact deployment fails even with an S3 read policy. How should you debug?

**Situation and task**

Find denied action, expected key and encryption type; confirm caller and scope.

**Action**

Check S3 object permission and KMS authorization separately. Evaluate key policy, identity permissions or grant as applicable and conditions/cross-account context. Correct only necessary approved key/action scope; do not disable encryption.

**Result to verify**

Authorized sandbox artifact decrypt/read succeeds in intended role and context; unrelated key denied.

**Rollback boundary**

Revert KMS or S3 grant if broader decrypt or unrelated access is introduced.

**Follow-up — Does s3:ListBucket authorize kms:Decrypt?**

No.

**Prevent recurrence**

Record encryption key/authorization contract; validate both services in preflight.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam415)

*References:* P0 · Original scenario · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [conditions kms](https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html) · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam417"></a>
### 9. A security tag condition unexpectedly allows or denies requests with missing tags. How do you investigate?

**Situation and task**

Identify statement effect, operator, action and tag context. Determine intended missing-tag behavior.

**Action**

Read documented absent-key semantics for IfExists, Null and negated operators. Check matching, conflicting and absent tag cases in a synthetic matrix or approved simulator. Restrict who can change security tags and alter only reviewed condition.

**Result to verify**

Intended tag access passes, wrong/absent tags follow approved policy, unauthorized tag edits denied.

**Rollback boundary**

Restore guardrail if wrong or untagged resources become accessible.

**Follow-up — Does IfExists necessarily make an Allow more restrictive?**

No. Absent-key behavior must be understood.

**Prevent recurrence**

Truth-table policy tests and controlled tag issuance.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam417)

*References:* P0 · Original scenario · [reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html) · [id_session tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

**Tricky questions**

<a name="iam501"></a>
### 10. Would you grant administrator access to diagnose it?

**Interview answer**

No. That widens exposure and obscures which permission is actually required. The denial could also be a resource policy, session restriction or organization guardrail which administrator access cannot override. I capture actual principal, requested action/resource, and applicable conditions, then test a minimal reviewed change in a designated environment.

**Follow-up — What if the problem is urgent?**

Escalate to approved incident or break-glass process; do not make ad hoc broad grants.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam502"></a>
### 11. Does a permissions boundary itself grant access to an API?

**Interview answer**

No. A boundary restricts the maximum permissions of the IAM identity rather than acting as a permission grant. In the normal identity-based path an attached policy still needs to allow the API within the boundary, other applicable restrictions and request context. I also inspect resource-based policy exceptions before assuming a boundary covers every grant.

**Follow-up — Does an Allow in a boundary alone authorize an operation?**

No.

*References:* P1 · Documentation-based · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

<a name="iam503"></a>
### 12. Can an IAM Allow defeat an explicit resource policy Deny?

**Interview answer**

No. A matching explicit deny in any applicable policy wins over an allow. I confirm that the Deny statement actually applies to the current principal, action, resources and conditions rather than assume every Deny applies universally. If it is intentional, changing the guardrail needs review rather than a larger identity policy.

**Follow-up — Does an unrelated Deny statement block everything?**

No. Only matching applicable statements affect the decision.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

<a name="iam504"></a>
### 13. Does AdministratorAccess always allow a member account principal to perform every action?

**Interview answer**

No. Even an administrator identity policy does not override matching explicit denies, applicable SCPs or RCPs, permission boundaries or session restrictions. Some service policy rules also need separate authorization. If a request fails, I check the effective policy scope and intended guardrails instead of promising that the managed AdministratorAccess policy grants unconditional access.

**Follow-up — Do SCPs grant administrator permissions themselves?**

No. They constrain a principal's available permissions.

*References:* P1 · Documentation-based · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [orgs_manage_policies_rcps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

<a name="iam505"></a>
### 14. Does an SCP block actions in the Organizations management account in the same way as a member account?

**Interview answer**

No. SCPs restrict principals in member accounts; they do not affect users or roles in the management account. Service-linked roles also have documented exemptions. I identify the account and principal type before interpreting SCP behavior and protect management-account access with appropriate controls and least privilege.

**Follow-up — Does this mean the management account needs no other protection?**

No. Apply identity, resource, authentication and operational controls.

*References:* P1 · Documentation-based · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

<a name="iam506"></a>
### 15. An assumed-role session ARN is granted permission directly by a same-account resource policy. Does an implicit deny in its boundary always block it?

**Interview answer**

No. AWS documents important same-account resource-policy exceptions for direct grants to particular session principals. An implicit boundary denial may not limit a grant made directly to a role session ARN, whereas a grant to the IAM role ARN behaves differently. I identify exact Principal and grant type before analysis. Applicable explicit denies still win.

**Follow-up — Can I generalize this exception to all cross-account resources?**

No. Cross-account authorization has a different evaluation path.

*References:* P1 · Documentation-based · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

<a name="iam516"></a>
### 16. If get-caller-identity works, can you conclude the caller has all expected permissions?

**Interview answer**

No. That API returns caller identity information and generally requires no permission even when an explicit deny is applied to that action. Success tells me account and ARN with which subsequent checks should be performed, not whether EC2, S3 or KMS actions will succeed. I verify the specific action and resource separately.

**Follow-up — Does it identify the exact user behind every assumed role?**

It returns the current caller/session identity; additional approved audit context may be needed to attribute the human or workload.

*References:* P1 · Documentation-based · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam517"></a>
### 17. Does a successful IAM policy simulation prove a production operation will work?

**Interview answer**

No. The simulator evaluates selected policies and supplied request context under its supported capabilities; it does not perform the operation and can differ from live service-specific authorization. Other policies, unsupported contexts, resource state or external service restrictions may affect reality. I use simulation as guidance then verify safely in the actual intended test scope.

**Follow-up — Should you test a destructive permission by deleting production data?**

No. Use a designated disposable resource or non-destructive validation path.

*References:* P1 · Documentation-based · [access_policies_testing policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam518"></a>
### 18. Does a condition using a missing context key always evaluate false?

**Interview answer**

No. Missing-key behavior depends on the operator and whether the test is negated or uses a special suffix such as IfExists. A missing key can produce different results from a present mismatched value, particularly in Deny statements. I consult the documented operator behavior and run matching, mismatched and absent-key tests for the intended request type.

**Follow-up — What must you inspect in addition to the operator?**

The statement Effect and whether that context key is available for the action.

*References:* P1 · Documentation-based · [reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html)

<a name="iam519"></a>
### 19. Does permission to call s3:GetObject automatically imply access to an SSE-KMS key?

**Interview answer**

No. Retrieving an SSE-KMS object may require KMS authorization for decryption separately from S3 object permissions. I check required key policy or appropriate identity permissions/grants, account boundaries and encryption context where relevant. I avoid bypassing encryption to resolve a deployment failure; correct the approved narrow authorization path.

**Follow-up — Do all encryption mechanisms use the same KMS permission checks?**

No. Confirm the actual encryption type and service operation.

*References:* P1 · Documentation-based · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [conditions kms](https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html)

<a name="iam520"></a>
### 20. Does every AssumeRole denial have an encoded authorization message you can decode?

**Interview answer**

No. Certain AWS failures return encoded authorization messages or additional context; support varies by service and error. Decoding requires appropriate permission and produces potentially sensitive policy details. I use the documented STS operation for authorized messages only, preserve redaction and rely on other audit/context evidence where an encoded message isn't supplied.

**Follow-up — Should every engineer have DecodeAuthorizationMessage rights?**

No. Grant appropriately scoped diagnostic access through the security process.

*References:* P1 · Documentation-based · [API_DecodeAuthorizationMessage](https://docs.aws.amazon.com/STS/latest/APIReference/API_DecodeAuthorizationMessage.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="topic-2"></a>
## 2. Assumption, temporary credentials and workload trust

**Scenarios**

<a name="iam403"></a>
### 21. A cross-account AssumeRole call fails. What is your approach?

**Situation and task**

Record target ARN, source principal ARN, error stage, and any required trust conditions.

**Action**

Verify source is authorized to assume exact target and trust names intended principal/account with matching conditions. Check external ID or MFA if required, organization guardrails and role duration constraints. Fix only confirmed input or scoped policy under review.

**Result to verify**

Approved source assumes role in test and resolves target account; unauthorized source remains denied.

**Rollback boundary**

Restore previous trust policy if unexpected principal could gain access; pause changes.

**Follow-up — Does successful assumption grant access to every target resource?**

No. Subsequent requests have separate permissions.

**Prevent recurrence**

Version trust policies and test both positive and negative assumption paths.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam403)

*References:* P0 · Original scenario · [reference_policies_evaluation logic cross account](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

<a name="iam407"></a>
### 22. A long deployment starts failing with ExpiredToken after an hour. How do you handle it?

**Situation and task**

Preserve deployment state; identify API failure, possible previous external effect and credential origin.

**Action**

Inspect provider chain and expiry without printing values. Check chaining constraints or static copied credentials. Use approved refreshable provider or renewal mechanism, reconcile deployment before replay and do not switch to broad long-term keys.

**Result to verify**

A test job renews credentials safely and completes intended operation without duplicate deploys.

**Rollback boundary**

Keep deploy paused until prior target state and compatible recovery path verified.

**Follow-up — Can increasing a role's configured maximum duration allow chained sessions over one hour?**

No.

**Prevent recurrence**

Use supported providers, checkpoints and idempotent external operations.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam407)

*References:* P0 · Original scenario · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

<a name="iam408"></a>
### 23. An engineer gets iam:PassRole denied while launching an instance or Lambda. Where do you look?

**Situation and task**

Record caller, service action, requested role ARN and actual denial.

**Action**

Verify caller has PassRole on intended role and supported service restriction, separate service create permission, and expected role trust. Do not grant wildcard PassRole. Apply narrowly reviewed grant only if role is approved for that caller/service.

**Result to verify**

Approved sandbox operation passes intended role; representative unauthorized role denied.

**Rollback boundary**

Revert if unrelated or higher privilege roles can be passed.

**Follow-up — Why might PassRole not appear as a standalone CloudTrail event?**

It is a checked permission within another API operation, not a separate invoked operation.

**Prevent recurrence**

Restrict approved role ARN/path and service conditions; maintain role creation boundaries.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam408)

*References:* P0 · Original scenario · [id_roles_use_passrole](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

<a name="iam409"></a>
### 24. A repository's OIDC assume role works on main but not on a pull request. What should you do?

**Situation and task**

Capture run event type, issuer, audience, expected subject and target role without raw web token.

**Action**

Compare provider's documented claim rules with trust conditions. Determine if PR denial intentionally protects release credentials. Keep deployment credentials unavailable to untrusted PR code; consider separate minimal validation role. Do not widen trust to arbitrary repos/branches.

**Result to verify**

Approved trusted release can assume role; untrusted PR cannot; test-only role remains scoped.

**Rollback boundary**

Revert trust change if unauthorized branch or fork can assume deploy role.

**Follow-up — Is PR denial necessarily a bug?**

No. It may enforce intended trust.

**Prevent recurrence**

Restrict issuer/audience/subject and separate validation from release.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam409)

*References:* P0 · Original scenario · [id_roles_providers_create_oidc](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) · [API_AssumeRoleWithWebIdentity](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoleWithWebIdentity.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

<a name="iam414"></a>
### 25. A service-to-service role trust is unexpectedly too broad. How do you tighten it?

**Situation and task**

Identify service, approved invoking account/resource and supported source context. Engage owner.

**Action**

Review trust and service-specific condition docs. Restrict to expected service and supported SourceArn/SourceAccount as appropriate. Test in sandbox before change. Distinguish AWS service confused deputy mitigations from third-party external ID. Do not wildcard principals to avoid condition debugging.

**Result to verify**

Approved service can assume role; unrelated source cannot; role usage audited.

**Rollback boundary**

Restore compatible approved trust if intended service fails; maintain containment if suspected exposure.

**Follow-up — Is SourceArn available for all service actions?**

No. Check service documentation and context.

**Prevent recurrence**

Use service-specific trust templates and review source conditions.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam414)

*References:* P0 · Original scenario · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html)

<a name="iam416"></a>
### 26. An EKS pod can unexpectedly use the broad node role. What is your response?

**Situation and task**

Record actual caller from authorized pod context, workload association and affected scope. Contain unintended access with owner.

**Action**

Review IRSA/Pod Identity binding and SDK provider chain, and node metadata reachability using supported controls, without retrieving metadata credentials. Correct scoped workload identity and fallback exposure; validate before changing node permissions needed by other workloads.

**Result to verify**

Pod uses intended role and representative node-only permission denied while required workload operations succeed.

**Rollback boundary**

Restore safe known-good workload/node configuration if business functions fail; keep unwanted access blocked.

**Follow-up — Does Kubernetes service account name automatically determine AWS role?**

No. AWS identity binding and provider configuration are needed.

**Prevent recurrence**

Separate workload and node identities; verify bindings and use supported metadata protections.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam416)

*References:* P0 · Original scenario · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

<a name="iam418"></a>
### 27. A third-party integration reports AccessDenied after rotating its AssumeRole external ID. What do you check?

**Situation and task**

Record target role, vendor principal and approved external ID change timeline without exposing unnecessary values.

**Action**

Verify provider uses the customer-specific external ID and targeted role trust matches. Confirm caller account, source authorization and conditions, coordinate correction through vendor and role owner. Do not remove required ExternalId or broaden principal trust.

**Result to verify**

Intended provider assumes test role, incorrect ID and unauthorized caller denied.

**Rollback boundary**

Restore approved previously compatible setup if safe, otherwise keep integration paused.

**Follow-up — Is an external ID a credential that can substitute for authenticated principal?**

No.

**Prevent recurrence**

Document coordinated external ID lifecycle and trust tests.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam418)

*References:* P0 · Original scenario · [id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

**Tricky questions**

<a name="iam507"></a>
### 28. Does an IAM group have its own access keys?

**Interview answer**

No. A group is a way to apply policies to a collection of IAM users. It is not a signed-request identity, doesn't have credentials and cannot appear as a Principal in a trust or resource policy. The users receive group permissions as part of evaluating their own requests.

**Follow-up — Can one user belong to multiple groups?**

Yes, subject to IAM quotas and configuration; all applicable permissions are evaluated.

*References:* P1 · Documentation-based · [id_groups](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html) · [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html)

<a name="iam508"></a>
### 29. If the role trust includes an AWS service, does that grant the role all permissions it needs?

**Interview answer**

No. The trust policy determines which principals may assume the role and under what conditions. The role's permissions and any applicable restrictions govern subsequent access. A Lambda function might successfully assume its execution role but fail to write logs or access a bucket because separate authorization is missing.

**Follow-up — Can the same trust support multiple approved principals?**

Yes, if configured appropriately and scoped deliberately.

*References:* P1 · Documentation-based · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)

<a name="iam509"></a>
### 30. If an instance has a role attached, will every application running on it necessarily use that role?

**Interview answer**

No. Application credential provider order and configuration determine the active identity; environment variables or static profiles can be selected instead. Network and metadata settings may also affect access to role credentials. Check actual identity from the intended runtime without exposing credentials before modifying policies.

**Follow-up — Should you curl the metadata credential endpoint and paste it in chat to debug?**

No. Avoid printing or sharing temporary credentials; verify caller identity and provider configuration instead.

*References:* P1 · Documentation-based · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)

<a name="iam510"></a>
### 31. A cross-account role's trust references the caller, but assumption is denied. Is trust the only required permission?

**Interview answer**

No. Cross-account AssumeRole typically requires the caller's source-side authorization and target trust, plus any applicable restrictions and conditions. The target trusting the principal alone is insufficient if its source account denies the STS request. I review both sides, then verify successful assumption and separate target resource permissions.

**Follow-up — Will an Allow to sts:AssumeRole on all roles bypass target trust?**

No.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic cross account](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

<a name="iam511"></a>
### 32. Does iam:PassRole let the caller manually assume that role?

**Interview answer**

No. PassRole is a permission checked when a service API is told to use a role. Manually obtaining role session credentials normally uses STS AssumeRole, requiring the applicable authorization and trust. PassRole is still sensitive because configuring a service with powerful role permissions may indirectly expand access.

**Follow-up — Is granting arbitrary PassRole safe if callers cannot use AssumeRole?**

No. They can potentially configure a service to use an overly powerful role.

*References:* P1 · Documentation-based · [id_roles_use_passrole](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)

<a name="iam512"></a>
### 33. Do temporary credentials consist only of an access key ID and secret access key?

**Interview answer**

No. Temporary credentials include a session token and expiration in addition to the key ID and secret access key. Clients must include the session token when signing requests with those credentials. Missing, expired or mismatched values cause authentication issues independent of resource policy. I avoid printing values and use supported providers.

**Follow-up — Can an expired token be extended by modifying its local file?**

No. Obtain a valid new session using authorized provider.

*References:* P1 · Documentation-based · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)

<a name="iam513"></a>
### 34. Can a role chained through AssumeRole use a 12-hour session because its configured maximum allows 12 hours?

**Interview answer**

No. Role chaining via AssumeRole limits the chained session duration to one hour. A request for longer duration fails even if the role itself is configured to permit longer sessions in other situations. I design renewal or separate protected workload identity around duration instead of trying to bypass the limit.

**Follow-up — Does every type of AWS credential issuance share this exact limit?**

No. Check the API and credential path's documented duration rules.

*References:* P1 · Documentation-based · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)

<a name="iam514"></a>
### 35. A key is removed from a repository and rotated. Are all earlier assumed-role sessions immediately gone?

**Interview answer**

Not necessarily. Existing temporary sessions have their own lifetime and authorization, and rotating a long-term key does not by itself establish that separately issued role sessions are revoked. I inspect assumption activity and use approved role-session revocation or targeted denial where needed. Verify old sessions no longer work within the incident plan.

**Follow-up — Does rotating a credential relieve need for activity review?**

No. Earlier effects may persist.

*References:* P1 · Documentation-based · [id_roles_use_revoke sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="topic-3"></a>
## 3. Access governance and compromise response

**Scenarios**

<a name="iam410"></a>
### 36. An IAM key is accidentally committed to a public repository. What do you do?

**Situation and task**

Treat it as compromised. Notify security owner, identify credential and activity window without copying secret.

**Action**

Disable or revoke exposed key through incident procedure, replace with scoped temporary identity where feasible, investigate authorized CloudTrail and other audit evidence, and contain suspicious actions. Clean repository history under owner direction but do not rely on deleting a commit. Check if existing role sessions need revocation.

**Result to verify**

Old key revoked, intended replacement works under scope, suspicious changes reconciled and exposure managed.

**Rollback boundary**

Never restore compromised key; use independently approved recovery identity.

**Follow-up — Does removing a commit revoke the key?**

No. Copies may persist.

**Prevent recurrence**

Secret scanning, short-lived roles, key inventory and rehearsed response.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam410)

*References:* P0 · Original scenario · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html) · [id_roles_use_revoke sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)

<a name="iam411"></a>
### 37. An Access Analyzer finding says a resource is accessible outside your account. How do you assess it?

**Situation and task**

Read finding type, resource, external principal and analyzer scope. Check documented sharing requirement.

**Action**

Compare finding to approved sharing and resource policy, including principal and conditions. If unintended, propose narrowly removing risky grant via owner review, validate resulting finding and permitted request; if intended, document justification in governance process.

**Result to verify**

Finding and effective sharing align with policy; approved principal still works; unwanted principal denied.

**Rollback boundary**

Restore required approved sharing if broken while maintaining unauthorized denial.

**Follow-up — Does a finding prove someone used the access?**

No. It describes an analyzed access path; audit usage separately.

**Prevent recurrence**

Review analyzer findings, version policy and approved exception rationale.

[Commands and interpretation](../cheatsheets/aws-iam.md#case-iam411)

*References:* P0 · Original scenario · [what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

**Tricky questions**

<a name="iam515"></a>
### 38. Does a clean IAM Access Analyzer finding list guarantee least privilege?

**Interview answer**

No. Findings reflect analyzer type, supported resources, scope and analyzed conditions. Absence of a finding does not prove permissions perfectly match operational need. Use owner-approved access design, policy validation, observed activity and sandbox positive and negative tests. Review findings and permissions over time as resources and workloads change.

**Follow-up — Can you automatically delete every unused permission reported?**

No. Rare but legitimate recovery and scheduled use needs owner validation.

*References:* P1 · Documentation-based · [what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

## Labs

These are offline reasoning fixtures, not AWS IAM simulation. No AWS account, identity, policy or credential is accessed.

### Lab 1. Policy evaluation boundaries

Run the local fixture from the repository root:

```bash
python3 tools/check_iam_decisions.py
```

Compare 13 synthetic decision-flag cases for identity grants, explicit denies, permission boundaries, session restrictions, cross-account grants and organization controls. Real IAM evaluation depends on exact policy types, principal/grant types, service and context. The fixture illustrates selected decisions only; validate real policy changes with the applicable AWS tools and authorized test identity.

### Lab 2. S3 resource ARN scope

The same fixture compares five synthetic action/resource combinations, including object versus bucket scope. Explain why ListBucket and GetObject use different ARN shapes and reject unintended access. This is a simplified string-pattern exercise, not complete IAM wildcard or condition evaluation.

[Home](../README.md) · [Concepts](aws-iam.md) · [Scenarios and tricky](aws-iam-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-iam.md)
