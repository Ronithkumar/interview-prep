# AWS IAM · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-iam.md) · [Scenarios](../interview-questions/aws-iam-scenarios-and-tricky.md) · [Safety guide](README.md)

Use only authorized read-only diagnostic calls with a designated identity and check target account/role before each action. Preserve evidence without logging tokens, access keys, private policy details or customer data. Permission changes, revocations and test actions require scoped approval. Synthetic exercises do not call AWS.

## Find the symptom

- [A Jenkins deployment gets AccessDenied. What next?](#case-iam401)
- [An EC2 application cannot access S3, although a role appears attached. What do you check?](#case-iam402)
- [A cross-account AssumeRole call fails. What is your approach?](#case-iam403)
- [S3 ListBucket works, but GetObject on the expected object fails. What next?](#case-iam404)
- [A policy allows an action, but an organization SCP still blocks it. How do you respond?](#case-iam405)
- [A role can read a resource but not after session-policy narrowing. What do you inspect?](#case-iam406)
- [A long deployment starts failing with ExpiredToken after an hour. How do you handle it?](#case-iam407)
- [An engineer gets iam:PassRole denied while launching an instance or Lambda. Where do you look?](#case-iam408)
- [A repository's OIDC assume role works on main but not on a pull request. What should you do?](#case-iam409)
- [An IAM key is accidentally committed to a public repository. What do you do?](#case-iam410)
- [An Access Analyzer finding says a resource is accessible outside your account. How do you assess it?](#case-iam411)
- [An assumed role can delete an object even though its permissions boundary does not allow DeleteObject. How do you investigate?](#case-iam412)
- [A newly attached IAM policy appears ineffective just after deployment. What next?](#case-iam413)
- [A service-to-service role trust is unexpectedly too broad. How do you tighten it?](#case-iam414)
- [A KMS-encrypted artifact deployment fails even with an S3 read policy. How should you debug?](#case-iam415)
- [An EKS pod can unexpectedly use the broad node role. What is your response?](#case-iam416)
- [A security tag condition unexpectedly allows or denies requests with missing tags. How do you investigate?](#case-iam417)
- [A third-party integration reports AccessDenied after rotating its AssumeRole external ID. What do you check?](#case-iam418)

## Case IAM401

[IAM401 · A Jenkins deployment gets AccessDenied. What next?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam401)

**Scope** — Pause deployment. Record actual caller, failed API action, resource ARN, request ID and conditions; compare intended release role.

**P · Confirm caller in the designated lab profile**

```bash
aws sts get-caller-identity --profile lab
```

**R · Evidence:** approved redacted logs and audit records.

**Interpret** — Wrong account or ARN means fix context first; expected identity shifts analysis to matching statements and service rules.

**Mitigate · C** — I’d capture the actual caller, action, resource ARN, request ID and conditions. I’d compare with the intended release role and correct the specific missing grant or condition through review. Check role trust if assumption failed; trace identity, resource, session, boundary and organization policies if the operation failed after assumption.

**Rollback** — I’d revert the policy revision if unrelated resources become accessible and keep the deploy paused.

**Verify** — I’d repeat the required operation in a test scope and confirm an unrelated operation remains denied. I’d add policy regression tests.

**Prevent** — Use scoped release roles and negative preflight tests; never substitute administrator credentials.

[reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

## Case IAM402

[IAM402 · An EC2 application cannot access S3, although a role appears attached. What do you check?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam402)

**Scope** — Identify failed action and target ARN; determine whether application uses intended profile credentials.

**R/P · Evidence and commands** — P: approved EC2 instance profile inspection and same-runtime get-caller-identity; redacted SDK failure log.

**Interpret** — Unexpected ARN suggests provider issue; expected ARN with denial suggests applicable policy or service restriction.

**Mitigate · C** — Inspect instance profile association and role permissions. Check identity in the same runtime context and credential provider order. Then review relevant bucket, S3 action/resource, KMS and endpoint restrictions. Restore intended provider or narrowly change the policy only after proof.

**Rollback** — Undo incorrect provider/policy change; don't install static keys as a workaround.

**Verify** — Approved test operation succeeds using expected role; unrelated object access denied.

**Prevent** — Use SDK credential provider, validate identity before work, monitor credential expiry.

[iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [id_roles_use_switch role ec2_instance profiles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2_instance-profiles.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html)

## Case IAM403

[IAM403 · A cross-account AssumeRole call fails. What is your approach?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam403)

**Scope** — Record target ARN, source principal ARN, error stage, and any required trust conditions.

**R/P · Evidence and commands** — P: get-caller-identity in source; R: redacted AssumeRole error, trust policy and source policy.

**Interpret** — Missing caller allow differs from trust condition mismatch; diagnose both sides.

**Mitigate · C** — Verify source is authorized to assume exact target and trust names intended principal/account with matching conditions. Check external ID or MFA if required, organization guardrails and role duration constraints. Fix only confirmed input or scoped policy under review.

**Rollback** — Restore previous trust policy if unexpected principal could gain access; pause changes.

**Verify** — Approved source assumes role in test and resolves target account; unauthorized source remains denied.

**Prevent** — Version trust policies and test both positive and negative assumption paths.

[reference_policies_evaluation logic cross account](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

## Case IAM404

[IAM404 · S3 ListBucket works, but GetObject on the expected object fails. What next?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam404)

**Scope** — Identify exact object key, encryption type, principal and error; note bucket/prefix constraints.

**R/P · Evidence and commands** — R: approved redacted error, bucket/object policy and encryption configuration; P: authorized test object read.

**Interpret** — List success establishes enumeration only; object or key policy may independently fail.

**Mitigate · C** — Separate list and object-read permissions, confirm s3:GetObject on actual object ARN. Check resource policy and KMS decrypt authorization for SSE-KMS when applicable, endpoint or ownership restrictions as relevant. Add only approved permissions after review.

**Rollback** — Remove grant if unrelated objects become accessible.

**Verify** — Expected test object can be read; unrelated prefix and key denied.

**Prevent** — Test list and object privileges independently and preserve encryption constraints.

[example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

## Case IAM405

[IAM405 · A policy allows an action, but an organization SCP still blocks it. How do you respond?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam405)

**Scope** — Identify caller, member account, action and organization policy path.

**R/P · Evidence and commands** — R: approved organization policy lineage and redacted authorization context; P: caller identity and designated test decision.

**Interpret** — Matching SCP denial means changing identity policy alone will not fix it.

**Mitigate · C** — Inspect approved SCP hierarchy and any relevant RCP, boundary and identity permissions. Determine whether denial is an intended organization control. Coordinate with security owner on a minimal reviewed policy revision only if business use is approved.

**Rollback** — Restore previous guardrail if scope grows beyond intended workloads.

**Verify** — Expected operation works only in approved test account/role, prohibited operations remain denied.

**Prevent** — Track policy ownership, version and test organizational controls in sandbox OU.

[orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

## Case IAM406

[IAM406 · A role can read a resource but not after session-policy narrowing. What do you inspect?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam406)

**Scope** — Compare role, session creation parameters, action and resource before and after.

**R/P · Evidence and commands** — R: approved session configuration and policy model; P: test session identity and authorization check.

**Interpret** — Narrow session policy may exclude identity-derived grant; direct resource policy grants need principal-specific analysis.

**Mitigate · C** — Inspect session policy intersection with role identity grants, boundaries and resource policy principal form. If necessary operation excluded, propose narrow approved scope rather than removing entire constraint. Test using new session in designated environment.

**Rollback** — Restore previous constrained session settings if unrelated access expands.

**Verify** — Expected new session reads intended resource; unrelated access remains denied.

**Prevent** — Validate session templates and record intended scope.

[API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

## Case IAM407

[IAM407 · A long deployment starts failing with ExpiredToken after an hour. How do you handle it?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam407)

**Scope** — Preserve deployment state; identify API failure, possible previous external effect and credential origin.

**R/P · Evidence and commands** — R: provider type and expiration timestamp; P: identity check with approved replacement session.

**Interpret** — Hour-boundary failure supports expiry/chaining hypothesis; unexpected provider can explain absent refresh.

**Mitigate · C** — Inspect provider chain and expiry without printing values. Check chaining constraints or static copied credentials. Use approved refreshable provider or renewal mechanism, reconcile deployment before replay and do not switch to broad long-term keys.

**Rollback** — Keep deploy paused until prior target state and compatible recovery path verified.

**Verify** — A test job renews credentials safely and completes intended operation without duplicate deploys.

**Prevent** — Use supported providers, checkpoints and idempotent external operations.

[API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

## Case IAM408

[IAM408 · An engineer gets iam:PassRole denied while launching an instance or Lambda. Where do you look?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam408)

**Scope** — Record caller, service action, requested role ARN and actual denial.

**R/P · Evidence and commands** — R: underlying launch or CreateFunction event and role ARN; P: caller identity.

**Interpret** — PassRole denial requires pass authorization; trust error reflects service assumption path.

**Mitigate · C** — Verify caller has PassRole on intended role and supported service restriction, separate service create permission, and expected role trust. Do not grant wildcard PassRole. Apply narrowly reviewed grant only if role is approved for that caller/service.

**Rollback** — Revert if unrelated or higher privilege roles can be passed.

**Verify** — Approved sandbox operation passes intended role; representative unauthorized role denied.

**Prevent** — Restrict approved role ARN/path and service conditions; maintain role creation boundaries.

[id_roles_use_passrole](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

## Case IAM409

[IAM409 · A repository's OIDC assume role works on main but not on a pull request. What should you do?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam409)

**Scope** — Capture run event type, issuer, audience, expected subject and target role without raw web token.

**R/P · Evidence and commands** — R: redacted OIDC setup and trust conditions; compare event type with official claim documentation.

**Interpret** — Subject/audience mismatch explains denial; determine desired policy before changing trust.

**Mitigate · C** — Compare provider's documented claim rules with trust conditions. Determine if PR denial intentionally protects release credentials. Keep deployment credentials unavailable to untrusted PR code; consider separate minimal validation role. Do not widen trust to arbitrary repos/branches.

**Rollback** — Revert trust change if unauthorized branch or fork can assume deploy role.

**Verify** — Approved trusted release can assume role; untrusted PR cannot; test-only role remains scoped.

**Prevent** — Restrict issuer/audience/subject and separate validation from release.

[id_roles_providers_create_oidc](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) · [API_AssumeRoleWithWebIdentity](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoleWithWebIdentity.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

## Case IAM410

[IAM410 · An IAM key is accidentally committed to a public repository. What do you do?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam410)

**Scope** — Treat it as compromised. Notify security owner, identify credential and activity window without copying secret.

**R/P · Evidence and commands** — R: redacted credential identifier, approved key metadata and audit record; never run exposed secret.

**Interpret** — Unknown use requires continuing impact analysis; key revocation and controlled replacement independently verified.

**Mitigate · C** — Disable or revoke exposed key through incident procedure, replace with scoped temporary identity where feasible, investigate authorized CloudTrail and other audit evidence, and contain suspicious actions. Clean repository history under owner direction but do not rely on deleting a commit. Check if existing role sessions need revocation.

**Rollback** — Never restore compromised key; use independently approved recovery identity.

**Verify** — Old key revoked, intended replacement works under scope, suspicious changes reconciled and exposure managed.

**Prevent** — Secret scanning, short-lived roles, key inventory and rehearsed response.

[best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html) · [id_roles_use_revoke sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)

## Case IAM411

[IAM411 · An Access Analyzer finding says a resource is accessible outside your account. How do you assess it?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam411)

**Scope** — Read finding type, resource, external principal and analyzer scope. Check documented sharing requirement.

**R/P · Evidence and commands** — R: authorized analyzer finding and resource policy scope; approved audit evidence when available.

**Interpret** — Approved external share may be expected; unrecognized path requires owner review and containment.

**Mitigate · C** — Compare finding to approved sharing and resource policy, including principal and conditions. If unintended, propose narrowly removing risky grant via owner review, validate resulting finding and permitted request; if intended, document justification in governance process.

**Rollback** — Restore required approved sharing if broken while maintaining unauthorized denial.

**Verify** — Finding and effective sharing align with policy; approved principal still works; unwanted principal denied.

**Prevent** — Review analyzer findings, version policy and approved exception rationale.

[what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

## Case IAM412

[IAM412 · An assumed role can delete an object even though its permissions boundary does not allow DeleteObject. How do you investigate?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam412)

**Scope** — Verify actual session ARN, account, resource policy principal and action; block destructive operations during review.

**R/P · Evidence and commands** — R: actual session ARN and redacted resource policy; P: approved simulator where supported and non-destructive test scope.

**Interpret** — Direct session grant can explain missing-boundary-allow behavior; a matching explicit deny remains decisive.

**Mitigate · C** — Check if same-account resource policy directly grants the session principal rather than role ARN. Review AWS evaluation exception, explicit denies, boundary, session and org policies. Narrow the unintended grant or apply the appropriate reviewed denial control instead of treating the boundary as universally limiting every resource grant.

**Rollback** — Revert policy changes if legitimate access breaks; preserve approved safeguards.

**Verify** — Sandbox decision checks show unauthorized delete denied and intended read works.

**Prevent** — Use deliberate principal selection, boundary-aware tests and explicit guardrails for sensitive resources.

[access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

## Case IAM413

[IAM413 · A newly attached IAM policy appears ineffective just after deployment. What next?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam413)

**Scope** — Compare policy-update time with failure; establish intended caller and configured state.

**R/P · Evidence and commands** — R: policy revision and failure time; P: identity and authorized bounded read test.

**Interpret** — Short-lived inconsistent results may indicate propagation; persistent failure points to policy or context mismatch.

**Mitigate · C** — Confirm actual identity, attachment, default managed version, resource and conditions. If evidence supports propagation delay, retry only safe read/idempotent action within bounded backoff. If failure persists, diagnose matching policies and service-specific authorization; don't repeatedly widen permissions.

**Rollback** — Revert any unintended broad changes and pause deployment until evidence clear.

**Verify** — Required safe test works under correct session, negative test denied, approved revision documented.

**Prevent** — Preflight permission checks and bounded propagation-aware retries.

[troubleshoot](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case IAM414

[IAM414 · A service-to-service role trust is unexpectedly too broad. How do you tighten it?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam414)

**Scope** — Identify service, approved invoking account/resource and supported source context. Engage owner.

**R/P · Evidence and commands** — R: trust policy and redacted service assumption record; P: approved test service only.

**Interpret** — Absent key under positive condition can deny intended request; broad trust needs review and supported constraints.

**Mitigate · C** — Review trust and service-specific condition docs. Restrict to expected service and supported SourceArn/SourceAccount as appropriate. Test in sandbox before change. Distinguish AWS service confused deputy mitigations from third-party external ID. Do not wildcard principals to avoid condition debugging.

**Rollback** — Restore compatible approved trust if intended service fails; maintain containment if suspected exposure.

**Verify** — Approved service can assume role; unrelated source cannot; role usage audited.

**Prevent** — Use service-specific trust templates and review source conditions.

[reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html)

## Case IAM415

[IAM415 · A KMS-encrypted artifact deployment fails even with an S3 read policy. How should you debug?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam415)

**Scope** — Find denied action, expected key and encryption type; confirm caller and scope.

**R/P · Evidence and commands** — R: failure service/action, approved key policy and object encryption metadata; P: designated test artifact read.

**Interpret** — Separate KMS denial rather than general S3 access can explain failure.

**Mitigate · C** — Check S3 object permission and KMS authorization separately. Evaluate key policy, identity permissions or grant as applicable and conditions/cross-account context. Correct only necessary approved key/action scope; do not disable encryption.

**Rollback** — Revert KMS or S3 grant if broader decrypt or unrelated access is introduced.

**Verify** — Authorized sandbox artifact decrypt/read succeeds in intended role and context; unrelated key denied.

**Prevent** — Record encryption key/authorization contract; validate both services in preflight.

[key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [conditions kms](https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html) · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

## Case IAM416

[IAM416 · An EKS pod can unexpectedly use the broad node role. What is your response?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam416)

**Scope** — Record actual caller from authorized pod context, workload association and affected scope. Contain unintended access with owner.

**R/P · Evidence and commands** — P: approved in-pod get-caller-identity; R: association, pod config and permitted metadata settings.

**Interpret** — Node role session ARN signals provider fallback or binding gap; don't assume merely missing IAM policy.

**Mitigate · C** — Review IRSA/Pod Identity binding and SDK provider chain, and node metadata reachability using supported controls, without retrieving metadata credentials. Correct scoped workload identity and fallback exposure; validate before changing node permissions needed by other workloads.

**Rollback** — Restore safe known-good workload/node configuration if business functions fail; keep unwanted access blocked.

**Verify** — Pod uses intended role and representative node-only permission denied while required workload operations succeed.

**Prevent** — Separate workload and node identities; verify bindings and use supported metadata protections.

[iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

## Case IAM417

[IAM417 · A security tag condition unexpectedly allows or denies requests with missing tags. How do you investigate?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam417)

**Scope** — Identify statement effect, operator, action and tag context. Determine intended missing-tag behavior.

**R/P · Evidence and commands** — R: exact policy and supported context key, synthetic cases, authorized test role.

**Interpret** — Difference only on missing tag isolates condition semantics; unexpected tag change indicates another privilege issue.

**Mitigate · C** — Read documented absent-key semantics for IfExists, Null and negated operators. Check matching, conflicting and absent tag cases in a synthetic matrix or approved simulator. Restrict who can change security tags and alter only reviewed condition.

**Rollback** — Restore guardrail if wrong or untagged resources become accessible.

**Verify** — Intended tag access passes, wrong/absent tags follow approved policy, unauthorized tag edits denied.

**Prevent** — Truth-table policy tests and controlled tag issuance.

[reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html) · [id_session tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

## Case IAM418

[IAM418 · A third-party integration reports AccessDenied after rotating its AssumeRole external ID. What do you check?](../interview-questions/aws-iam-scenarios-and-tricky.md#iam418)

**Scope** — Record target role, vendor principal and approved external ID change timeline without exposing unnecessary values.

**R/P · Evidence and commands** — R: redacted error, approved trust and vendor config metadata; P: sanctioned test provider assumption only.

**Interpret** — Correct principal but mismatched external ID can explain denial; check both sides before changes.

**Mitigate · C** — Verify provider uses the customer-specific external ID and targeted role trust matches. Confirm caller account, source authorization and conditions, coordinate correction through vendor and role owner. Do not remove required ExternalId or broaden principal trust.

**Rollback** — Restore approved previously compatible setup if safe, otherwise keep integration paused.

**Verify** — Intended provider assumes test role, incorrect ID and unauthorized caller denied.

**Prevent** — Document coordinated external ID lifecycle and trust tests.

[id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)
