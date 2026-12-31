# AWS IAM · 46 interview questions

<!-- expanded-subject: aws-iam -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-iam.md) · [Scenarios and tricky](aws-iam-scenarios-and-tricky.md)

Start with IAM identities, policies and temporary credentials. Then follow an authorization request from principal to action, resource and conditions. Use the scenario questions to practice narrowing access without granting broad permissions.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-iam-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-iam.md).
- [1. Identity fundamentals and credential choices](#topic-1) · 9 questions · [Basic](#iam101) / [Intermediate](#iam202)
- [2. Policy structure, boundaries and evaluation](#topic-2) · 15 questions · [Basic](#iam107) / [Intermediate](#iam203) / [Advanced](#iam301)
- [3. Roles, workload identity and cross-account access](#topic-3) · 14 questions · [Basic](#iam111) / [Intermediate](#iam201) / [Advanced](#iam306)
- [4. Analysis, least privilege and troubleshooting](#topic-4) · 8 questions · [Basic](#iam115) / [Intermediate](#iam212) / [Advanced](#iam309)

<a name="topic-1"></a>
## 1. Identity fundamentals and credential choices

**Basic**

<a name="basic"></a>
<a name="iam101"></a>
### 1. How would you explain least privilege in IAM?

**Interview answer**

I’d grant a workload identity only the operations it needs on the intended resources, with conditions where appropriate. I’d prefer temporary role credentials and verify both allowed and denied behavior. For example, a release job can upload to its application's artifact prefix without being able to delete unrelated buckets. Least privilege is an ongoing review process, not a one-time policy template.

**Follow-up — How would you prove the scope is narrow?**

Test the required operation plus a representative prohibited action in a designated test scope.

*References:* P0 · Original on a reported topic · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="iam102"></a>
### 2. What is IAM and how does authentication differ from authorization?

**Interview answer**

IAM is AWS's system for controlling identities and access. Authentication establishes which principal is making a request, including a user or temporary role session. Authorization evaluates policies and contextual conditions to determine whether that principal is allowed to perform an action on a resource. For example, a valid access token can identify a role but does not grant all S3 operations.

**Follow-up — Does a successful console login mean every API call is allowed?**

No. The permissions for the resulting identity are separately evaluated.

*References:* P0 · Documentation-based · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam103"></a>
### 3. How do the AWS account root user, IAM users, groups and roles differ?

**Interview answer**

The root user represents the AWS account and is not an IAM user. I reserve root for tasks that require it and secure it strongly. IAM users are identities that may have persistent credentials, groups collect users for permission management, and roles are assumed identities with temporary credentials. For workloads and federated workforce access I prefer roles rather than embedding user keys.

**Follow-up — Can a group itself assume a role or appear as Principal?**

No. A group is a permission assignment mechanism for users, not a principal.

*References:* P0 · Documentation-based · [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html) · [id_groups](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html) · [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam104"></a>
### 4. What are an ARN and a principal?

**Interview answer**

An ARN identifies an AWS resource or IAM entity in a specific partition and namespace. The principal is the identity making a request, or the trusted entity referenced in a resource or trust policy. An IAM role ARN and an STS assumed-role session ARN are different forms of identity and may have different policy evaluation consequences. I record the actual session rather than guessing from the user's display name.

**Follow-up — Does every ARN contain a Region?**

No. IAM roles are global within their partition; service-specific ARN formats vary.

*References:* P0 · Documentation-based · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html)

<a name="iam105"></a>
### 5. What is the difference between managed and inline policies?

**Interview answer**

A managed policy is a standalone reusable document that can be attached to multiple users, groups or roles; it can be AWS-managed or customer-managed. An inline policy is directly embedded in one identity and has that lifecycle. I choose customer-managed policies for controlled reuse and review, then use targeted policies when tighter ownership is required. An AWS-managed policy can change as AWS updates it.

**Follow-up — Can a group have an inline policy?**

Yes. Its permissions apply to users in the group.

*References:* P0 · Documentation-based · [access_policies_managed vs inline](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_managed-vs-inline.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

<a name="iam106"></a>
### 6. What are credentials and why prefer short-lived ones?

**Interview answer**

AWS long-term access keys include an access key ID and secret key, while temporary credentials also require a session token and have an expiration time. I prefer role-based credentials obtained through STS or a service credential provider because long-lived static keys increase exposure if copied. Temporary credentials still need appropriate scopes, isolation and expiration handling.

**Follow-up — Does temporary mean permissionless or safe to publish?**

No. The active session can do anything its effective permissions allow.

*References:* P0 · Documentation-based · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam119"></a>
### 7. Why should you enable MFA for privileged human access?

**Interview answer**

MFA requires an additional authentication factor, reducing the chance that possession of one password alone is enough to sign in. I enable it for root and privileged human access under account policy, prefer federation and short-lived sessions, and keep recovery processes protected. I don't impose interactive MFA on automated workloads; those need narrowly scoped workload identities.

**Follow-up — Does MFA itself grant additional IAM rights?**

No. It strengthens authentication and can be required through applicable policy conditions.

*References:* P0 · Documentation-based · [id_credentials_mfa](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_mfa.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [what is](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)

**Intermediate**

<a name="iam202"></a>
### 8. How do you manage human access without sharing IAM user credentials?

**Interview answer**

I use a federated workforce identity, typically IAM Identity Center or an approved identity provider, and assign access through groups and permission sets. Users receive temporary access to the appropriate account and role, with individual authentication, MFA and audit trail. I reserve emergency access for protected, reviewed break-glass procedures. I avoid sharing keys or a common administrative user.

**Follow-up — Does Identity Center remove the need for least privilege?**

No. Review account assignments, permission sets and session permissions.

*References:* P1 · Documentation-based · [what is](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [id_credentials_mfa](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_mfa.html)

<a name="iam215"></a>
### 9. How would you rotate a long-lived access key that cannot yet be replaced with roles?

**Interview answer**

First inventory the services using the key and map their ownership. Under an approved rotation plan, introduce a replacement credential through the protected secret store, test consumers in scope, deactivate the old key after cutover, and monitor failures before removal. For compromise, containment urgency may require immediate revocation. I plan to migrate eligible workload identities to temporary credentials.

**Follow-up — What should be logged during rotation?**

Key identifier or controlled metadata and validation outcomes; never the secret access key.

*References:* P1 · Documentation-based · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)

<a name="topic-2"></a>
## 2. Policy structure, boundaries and evaluation

**Basic**

<a name="iam107"></a>
### 10. What elements are common in IAM permission policy JSON?

**Interview answer**

A permissions policy contains statements that identify an Effect of Allow or Deny, an Action or NotAction, and Resource or NotResource where applicable. Conditions can restrict requests based on context, while Sid is optional metadata. A Principal belongs in resource-based policies and trust policies, not identity-based policies. I use the service's IAM action/resource reference rather than assuming every API supports resource scoping.

**Follow-up — Is Version the revision number of the policy?**

No. Version indicates the policy language version, commonly 2012-10-17.

*References:* P0 · Documentation-based · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html) · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html)

<a name="iam108"></a>
### 11. How do identity-based policies and resource-based policies differ?

**Interview answer**

Identity-based policies attach to an IAM user, group or role and describe what that identity can access. Resource-based policies attach to supported resources and specify principals that can access them. S3 bucket policies are a common example. Their interaction depends on account boundaries, principal type and other restrictions, so I determine whether the request is same-account or cross-account before reasoning about the effective result.

**Follow-up — Does an IAM identity policy contain a Principal field?**

No, its identity comes from the attachment.

*References:* P0 · Documentation-based · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

<a name="iam109"></a>
### 12. What is the difference between an implicit deny and an explicit deny?

**Interview answer**

An implicit deny is the default when no applicable permission grants a request. An explicit deny is a matching Deny statement in an applicable policy. An explicit deny takes precedence over otherwise applicable grants. When diagnosing an operation I distinguish the missing Allow from an intentional guardrail that must not be removed merely to make a build green.

**Follow-up — What if I attach a new Allow next to explicit Deny?**

The applicable explicit deny continues to win.

*References:* P0 · Documentation-based · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)

<a name="iam110"></a>
### 13. What is a condition in IAM and when is it useful?

**Interview answer**

Conditions restrict a statement based on information in the request, such as the principal ARN, a resource tag or a source service. I use conditions to limit access to the intended account, environment or workload, subject to support for each action and key. I test both matching and nonmatching requests, including cases where the key is absent, because operator semantics matter.

**Follow-up — Can every global condition key appear in every request?**

No. Check each key's documented availability and service support.

*References:* P0 · Documentation-based · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html) · [reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

<a name="iam118"></a>
### 14. What is the difference between s3:ListBucket and s3:GetObject?

**Interview answer**

ListBucket covers enumeration of a bucket's keys and normally uses the bucket ARN. GetObject reads an object, so it uses the object ARN or allowed prefix pattern. A role that can list a bucket does not automatically have permission to read all objects and vice versa. I separate statements and use supported prefix conditions for listing where appropriate.

**Follow-up — Would using an object ARN as the only resource grant ListBucket?**

No. The ListBucket action requires the appropriate bucket resource type.

*References:* P0 · Documentation-based · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html) · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html)

**Intermediate**

<a name="iam203"></a>
### 15. How do IAM policy wildcards and ARN patterns affect scope?

**Interview answer**

A wildcard may match many actions or resources, sometimes more than expected. I choose exact API actions and resource ARNs where supported, and condition keys for tighter constraints where resource scoping is unavailable. S3 is a useful example: bucket and object ARNs differ. I use wildcard actions only with an understood reason and validate unexpected access separately.

**Follow-up — Is Resource star always a security error?**

No; some APIs do not support resource-level permissions, but constrain conditions when supported and minimize actions.

*References:* P1 · Documentation-based · [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam204"></a>
### 16. How do you use IAM permissions boundaries?

**Interview answer**

A permissions boundary sets the maximum identity-based permissions of an IAM user or role. It does not provide permission by itself; the attached identity policy must permit the action within the boundary. I use it to delegate role creation without letting developers define more powerful roles than permitted. For resource-based grants, I also check the principal type and exact evaluation exception.

**Follow-up — Will an Allow in a boundary grant a permission if no identity policy allows it?**

No. A boundary limits, rather than grants, identity-based permissions.

*References:* P1 · Documentation-based · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)

<a name="iam205"></a>
### 17. How do SCPs and RCPs differ?

**Interview answer**

SCPs constrain permissions available to principals in AWS Organizations member accounts; RCPs constrain permissions available against supported resources in member accounts. Neither grants permissions by itself. I check organization policy along the resource or principal account's hierarchy when investigating denials, with exceptions for management account and service-linked roles as documented. I coordinate guardrail changes with the organization owner.

**Follow-up — Does AdministratorAccess override an applicable SCP deny?**

No. An attached administrator policy cannot override a matching organization guardrail.

*References:* P1 · Documentation-based · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [orgs_manage_policies_rcps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

<a name="iam206"></a>
### 18. What is an STS session policy?

**Interview answer**

A session policy is an additional constraint passed when creating certain temporary sessions. The session's identity-based permissions are the intersection of the role's identity permissions and session policy; it cannot grant capabilities that the role lacks. I use it to narrow a delegated task temporarily. Some directly granted same-account resource permissions require particular attention to the principal and policy type.

**Follow-up — Can a session policy give an otherwise read-only role S3 write access?**

No; it cannot expand the role's identity permissions.

*References:* P1 · Documentation-based · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)

**Advanced**

<a name="advanced"></a>
<a name="iam301"></a>
### 19. How does an explicit deny affect an allow?

**Interview answer**

An applicable explicit deny wins. I’d trace the principal, resource policy, boundaries, session restrictions and organization policies. The exact evaluation depends on the principal and grant type. For example an S3 policy with a matching Deny prevents writes even if the workload role's identity policy grants that API. I identify the guardrail owner and reason before changing it.

**Follow-up — Does the message AccessDenied always tell you which policy denied it?**

No. Enhanced context varies by service and account context, so use the available evidence.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)

<a name="iam302"></a>
### 20. What nuance matters when a same-account resource policy grants a role session directly?

**Interview answer**

A same-account resource grant directly to a role session ARN can be treated differently from a grant to the IAM role ARN. In the direct-session case, implicit denial in identity, boundary or session policy does not necessarily limit the resource grant under AWS's documented rules; a matching explicit deny still applies. A role ARN grant is subject to the boundary/session constraints. I avoid using a simplistic union/intersection formula without identifying the principal.

**Follow-up — Can a resource policy defeat an applicable explicit deny?**

No.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)

<a name="iam303"></a>
### 21. How do allow-list SCPs interact with inherited organization policies?

**Interview answer**

An action needs to be within the applicable SCP permission space at each applicable level of the organization's root-to-account hierarchy. A restrictive SCP at a parent cannot be expanded by a broader Allow below it, and an applicable explicit deny blocks it. I inspect the effective path rather than only the account's attached policy. Then I separately inspect IAM permissions that actually grant access.

**Follow-up — Does an allow-list SCP mean every allowed action is usable?**

No. Identity or resource authorization must still grant access.

*References:* P1 · Documentation-based · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)

<a name="iam304"></a>
### 22. How do service-specific authorization rules complicate IAM evaluation?

**Interview answer**

IAM's general policy evaluation model is necessary but not always sufficient. Some services have special policy requirements, for example KMS key policies or IAM role trust policies that must authorize the access path. Other services support additional controls such as access point or VPC endpoint policies. I consult the service-specific action and permission model rather than infer all behavior from a generic Allow.

**Follow-up — Can an S3 Allow alone make a KMS-encrypted object readable?**

Not necessarily. The required KMS access must also be approved.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html)

<a name="iam305"></a>
### 23. How do you design tag-based access control without allowing privilege escalation?

**Interview answer**

Attribute-based access control uses trusted principal, resource or session attributes in policy conditions. I ensure that relevant tag keys are governed, restrict who can set or alter security-sensitive tags, and verify supported condition keys for each operation. Otherwise a caller could relabel a resource or identity to fit its own authorization rules. I test tag absence as well as allowed and denied combinations.

**Follow-up — Is an arbitrary user-provided session tag sufficient for a trusted authorization decision?**

No. The role's trust and tag-issuance policy must constrain it.

*References:* P1 · Documentation-based · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html) · [id_session tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam312"></a>
### 24. How do condition operators behave when a request key is missing?

**Interview answer**

Missing condition keys affect evaluation differently depending on the operator. Ordinary positive comparisons generally don't match missing keys, while negated conditions and special operators such as IfExists or Null have different semantics. I review the documented truth table for the exact operator and test absent-key cases, especially in Deny statements, to avoid unintended broad denial or permission.

**Follow-up — Does a negated condition always fail closed when a key is missing?**

No. Verify the operator and effect; negated comparisons may match when the key is absent.

*References:* P1 · Documentation-based · [reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

<a name="topic-3"></a>
## 3. Roles, workload identity and cross-account access

**Basic**

<a name="iam111"></a>
### 25. What does AssumeRole return?

**Interview answer**

The STS AssumeRole API returns temporary credentials consisting of an access key ID, secret access key and session token, with an expiration time and assumed-role identity. The caller uses those credentials for subsequent requests, subject to role and session authorization. I let a supported provider refresh them when possible rather than manually placing credentials in persistent configuration.

**Follow-up — Does AssumeRole automatically change your whole terminal session?**

No. The caller must use the returned credentials or a configured provider; avoid displaying them.

*References:* P0 · Documentation-based · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)

<a name="iam112"></a>
### 26. What is a service principal?

**Interview answer**

A service principal identifies an AWS service in a policy, for example ec2.amazonaws.com in a role trust policy for EC2, or lambda.amazonaws.com for a Lambda execution role. It authorizes the relevant service to use the role under the documented conditions. I separately define permissions for the task performed by that service and validate the actual service context.

**Follow-up — Does trusting EC2 authorize any API action by an application?**

No. The resulting session's permissions are determined separately.

*References:* P0 · Documentation-based · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

<a name="iam113"></a>
### 27. What is an instance profile in EC2?

**Interview answer**

An instance profile is an IAM container used to deliver a role to an EC2 instance. In the console role and profile names may match because both can be created together, but the API treats them separately. The application obtains rotating role credentials through the supported SDK provider; it should not store a user access key on disk.

**Follow-up — Can you attach an arbitrary number of IAM roles to one EC2 instance profile?**

No. An instance profile contains one role at a time.

*References:* P0 · Documentation-based · [id_roles_use_switch role ec2_instance profiles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2_instance-profiles.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

<a name="iam114"></a>
### 28. How does a Lambda execution role differ from a service-linked role?

**Interview answer**

A Lambda function uses an execution role whose trust allows Lambda to assume it and whose permissions define access to logs and other AWS resources. A service-linked role is a role tied to a specific AWS service and managed for its documented service operations. I use the correct purpose-built role and avoid reusing an unrelated highly privileged role.

**Follow-up — Can every service-linked role's permissions be freely edited?**

No. Service-linked role management is controlled by the linked service's documented behavior.

*References:* P0 · Documentation-based · [id_roles_create service linked role](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create-service-linked-role.html) · [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

**Intermediate**

<a name="intermediate"></a>
<a name="iam201"></a>
### 29. What is a role trust policy for?

**Interview answer**

It specifies who can assume the role under which conditions. Permissions policies then help determine what that role session can do. For instance, an EC2 role can trust the EC2 service while a separate permissions policy allows only reads from one artifact bucket. For cross-account assumption I check both the caller's authorization and the target role's trust.

**Follow-up — Can a trust policy alone grant S3 permissions to the resulting role?**

No. Its purpose is to govern assumption of that role.

*References:* P1 · Documentation-based · [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)

<a name="iam207"></a>
### 30. How do you grant access from one AWS account to another?

**Interview answer**

I identify the source account principal and the target resource. A common design is for the caller to be authorized to call STS AssumeRole and for the target role trust to permit that caller. The workload then uses the role's temporary credentials and scoped target permissions. Direct cross-account resource grants may instead require both account-side authorizations. I audit the actual account and session after assumption.

**Follow-up — Can the target trust alone normally grant cross-account access?**

No. The source identity needs authorization for the relevant cross-account request.

*References:* P1 · Documentation-based · [reference_policies_evaluation logic cross account](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

<a name="iam208"></a>
### 31. What is iam:PassRole and why is it security-sensitive?

**Interview answer**

PassRole allows an authorized principal to configure an AWS service to use a specific IAM role when performing an operation such as launching an instance or creating a function. It does not itself let the caller assume the role. I scope it to approved role ARNs and the intended service where supported because passing an overprivileged role can indirectly expand access.

**Follow-up — Is PassRole typically a standalone CloudTrail event?**

No. It is a permission checked as part of service operations; inspect the underlying event.

*References:* P1 · Documentation-based · [id_roles_use_passrole](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

<a name="iam209"></a>
### 32. How do you prevent the confused deputy problem in cross-account role assumption?

**Interview answer**

For a third-party service assuming customer roles I use a trust condition with a unique external ID that the provider associates with the correct customer, plus explicit trusted principal. For AWS service-to-service access I use supported source conditions such as SourceArn or SourceAccount where relevant. I validate the service-specific conditions and do not treat an external ID as a secret or sole authentication method.

**Follow-up — Is an external ID the same as an access token?**

No. It is contextual protection against a confused deputy, not the principal's credential.

*References:* P1 · Documentation-based · [id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)

<a name="iam210"></a>
### 33. How would you configure a CI pipeline to access AWS without long-lived keys?

**Interview answer**

For a CI system on EC2 I can use a scoped instance role where agent trust and isolation are suitable. For a CI identity provider that supports OIDC, I configure a role trust policy limiting issuer, audience and claims to the intended repository or protected deployment context. The job obtains short-lived credentials rather than storing broad access keys. I test identity and prohibited operations in a test account.

**Follow-up — Does any OIDC token from the provider get access automatically?**

No. Conditions and claims must match the target role's trust.

*References:* P1 · Documentation-based · [id_roles_providers_create_oidc](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html) · [API_AssumeRoleWithWebIdentity](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoleWithWebIdentity.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam211"></a>
### 34. How do EKS workload identities differ from the node's IAM role?

**Interview answer**

The node role is for node-level AWS operations, not an ideal shared identity for every application pod. IRSA uses an OIDC trust and service account relationship; EKS Pod Identity uses its own service account association and credential mechanism. I choose the supported setup, scope each workload role and ensure application credential resolution doesn't fall back unexpectedly to the node role.

**Follow-up — Do Kubernetes RBAC permissions automatically grant AWS IAM permissions?**

No. They govern different authorization systems.

*References:* P1 · Documentation-based · [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html) · [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

**Advanced**

<a name="iam306"></a>
### 35. Why does role chaining have duration constraints?

**Interview answer**

When already using an assumed IAM role session and assuming another role via AssumeRole, the chained session has a maximum duration of one hour even if the target role allows a longer session. I design long-running jobs around a suitable credential provider and renewal or safe checkpoints. I don't extend static key life to avoid handling expiration.

**Follow-up — Does configuring 12 hours on a target role permit a chained 12-hour session?**

No. The role-chaining constraint still applies.

*References:* P1 · Documentation-based · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)

<a name="iam307"></a>
### 36. How do temporary credentials refresh and what happens when the process caches them?

**Interview answer**

Supported AWS SDK or CLI credential providers can refresh role credentials depending on source and provider capabilities. A process that copies temporary credential values into static environment variables may continue using them until expiry and then fail rather than refresh. I verify the actual provider chain, credential lifetime and workload runtime. Never log key values or print tokens when debugging.

**Follow-up — Does the presence of an instance profile guarantee the application uses it?**

No. Another configured provider may take precedence.

*References:* P1 · Documentation-based · [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

<a name="iam308"></a>
### 37. How would you revoke potentially compromised role sessions?

**Interview answer**

I identify the affected role, assumption path, exposed activity and blast radius. IAM has a documented role session revocation approach that denies requests using sessions issued before a cutoff. I coordinate impact on legitimate workloads, disable or constrain the compromised assumption path, and rotate any underlying long-term credentials. I verify old access is blocked and authorized workloads obtain usable replacements.

**Follow-up — Is rotating a user's key enough to revoke all existing role sessions?**

Not necessarily; existing temporary sessions require separate containment and verification.

*References:* P1 · Documentation-based · [id_roles_use_revoke sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam311"></a>
### 38. Why can a trust policy naming an account root ARN be broader than expected?

**Interview answer**

In a trust policy, specifying an account principal such as the account root ARN can delegate authority to that account, not merely allow its root user's login. Principals in that account may need appropriate source-side permissions to assume the role. I prefer specifically intended role principals and conditions, and verify cross-account authorization paths with the target and source account owners.

**Follow-up — Does trusting an entire account automatically grant every user in it AssumeRole?**

Not by itself; source-side authorization and all relevant constraints still apply.

*References:* P1 · Documentation-based · [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html) · [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) · [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)

<a name="topic-4"></a>
## 4. Analysis, least privilege and troubleshooting

**Basic**

<a name="iam115"></a>
### 39. What is IAM Access Analyzer and how can it support least privilege?

**Interview answer**

Access Analyzer helps identify supported resource access paths, validate policy syntax and provide policy guidance, with different analyzer findings for external, unused or internal access as configured. I use findings to prioritize review and validate proposed permissions. It is not a promise that every access path or actual use is fully captured, so I combine findings with owner review and controlled tests.

**Follow-up — Does no finding prove a resource cannot be accessed by any unwanted principal?**

No. Coverage, analyzer scope, service support and policy assumptions matter.

*References:* P0 · Documentation-based · [what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

<a name="iam116"></a>
### 40. What is the IAM policy simulator and when should you use it?

**Interview answer**

The simulator estimates authorization decisions for selected actions, resources, principals and context without making actual service requests. It is useful for developing or diagnosing policies, but its capabilities differ from live AWS evaluation for some policy types and context. I use results as supporting evidence and verify the intended and unintended operation in an authorized test environment.

**Follow-up — Can the simulator execute a deployment?**

No. It simulates permission decisions, not service behavior or production changes.

*References:* P0 · Documentation-based · [access_policies_testing policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam117"></a>
### 41. How do you find who is making AWS CLI requests?

**Interview answer**

I use aws sts get-caller-identity with the approved profile and compare the returned account and ARN with the intended identity. I inspect profile selection and provider precedence if unexpected, without exposing credentials. This first check avoids diagnosing the wrong account or changing its policies unnecessarily. I then identify the API action, resource and service context.

**Follow-up — Does get-caller-identity prove the caller has S3 list permissions?**

No. It identifies the current caller; other actions require separate authorization.

*References:* P0 · Documentation-based · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

**Intermediate**

<a name="iam212"></a>
### 42. How do you investigate AccessDenied using CloudTrail?

**Interview answer**

I first capture the exact error, request ID, time, account, caller and resource, then compare the corresponding authorized audit records where available. CloudTrail event history covers management events within its documented scope, not all data events. I inspect effective policies and request context without publicizing sensitive fields. I distinguish a missing allow from an intentional deny or wrong identity before proposing a minimal change.

**Follow-up — Does no CloudTrail event mean no request happened?**

No. Logging configuration, event type, Region and timing affect visibility.

*References:* P1 · Documentation-based · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html) · [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

<a name="iam213"></a>
### 43. How do you use an encoded authorization failure message safely?

**Interview answer**

Certain AWS authorization failures include an encoded message that an authorized principal can decode with STS DecodeAuthorizationMessage. I keep the message and decoded context restricted because they may reveal policy details and resource information. I compare the decoded decision with the intended caller and guardrails. Not all services or errors provide such a message, and permission to decode is itself restricted.

**Follow-up — Should you decode the value on a public website?**

No. Use the authorized STS API and protect the output.

*References:* P1 · Documentation-based · [API_DecodeAuthorizationMessage](https://docs.aws.amazon.com/STS/latest/APIReference/API_DecodeAuthorizationMessage.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam214"></a>
### 44. How do you roll out an IAM policy change safely?

**Interview answer**

I start with a documented use case and minimal actions, resources and conditions. Review policy validation and simulator results, test allowed and denied behavior in a dedicated non-production role, then deploy the versioned change under approval. Monitor expected operation and unexpected access, and keep the last reviewed policy version available for restoration if needed.

**Follow-up — Does a successful single allowed test validate least privilege?**

No. Include negative tests for unrelated resources or actions.

*References:* P1 · Original on a reported topic · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html) · [access_policies_testing policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [access_policies_managed vs inline](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_managed-vs-inline.html) · [E60](../research/INTERVIEW-EXPERIENCES.md#e60)

**Advanced**

<a name="iam309"></a>
### 45. How do you deal with a policy change not appearing immediately?

**Interview answer**

IAM changes may take time to propagate because AWS uses a distributed service. I confirm the policy version and actual caller before assuming propagation delay, then retry only a safe read or idempotent operation with bounded backoff. If failure persists I inspect conditions, guardrails and service-specific policies. I avoid repeatedly broadening permissions while evidence is still inconsistent.

**Follow-up — Should you treat every AccessDenied immediately after an update as eventual consistency?**

No. Verify policy attachment and decision context first.

*References:* P1 · Documentation-based · [troubleshoot](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot.html) · [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

<a name="iam310"></a>
### 46. How do you choose between IAM Access Analyzer generation and a manually authored policy?

**Interview answer**

Access Analyzer can use available CloudTrail activity to help generate policy recommendations for supported use, which may reduce overly broad initial permissions. I review generated policies against all planned workloads and recovery paths because observation windows and logged activity may omit rare but legitimate actions. I explicitly scope resources and conditions, validate and test before replacing an existing policy.

**Follow-up — Does observed activity prove all unobserved permissions are unnecessary?**

No. Rare recovery or scheduled tasks may not occur during the sample window.

*References:* P1 · Documentation-based · [what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) · [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) · [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html)

## Quick revision

- [How would you explain least privilege in IAM?](#iam101) · [How do you manage human access without sharing IAM user credentials?](#iam202)
- [What elements are common in IAM permission policy JSON?](#iam107) · [How do IAM policy wildcards and ARN patterns affect scope?](#iam203) · [How does an explicit deny affect an allow?](#iam301)
- [What does AssumeRole return?](#iam111) · [What is a role trust policy for?](#iam201) · [Why does role chaining have duration constraints?](#iam306)
- [What is IAM Access Analyzer and how can it support least privilege?](#iam115) · [How do you investigate AccessDenied using CloudTrail?](#iam212) · [How do you deal with a policy change not appearing immediately?](#iam309)

## References

Official technical references reviewed in this chapter.

- [access_policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html)
- [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [reference_policies_evaluation logic_policy eval denyallow](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)
- [access_policies_boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)
- [reference_policies_elements_principal](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)
- [id_roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)
- [id_roles_update role trust policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_update-role-trust-policy.html)
- [API_AssumeRole](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)
- [id_credentials_temp](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)
- [best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [id_users](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_users.html)
- [id_groups](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html)
- [access_policies_managed vs inline](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_managed-vs-inline.html)
- [reference_policies_elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html)
- [reference_policies_elements_condition](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition.html)
- [reference_policies_elements_condition_operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html)
- [reference_policies_condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html)
- [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [orgs_manage_policies_rcps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html)
- [reference_policies_evaluation logic cross account](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html)
- [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)
- [id_roles_use_switch role ec2_instance profiles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2_instance-profiles.html)
- [id_roles_use_passrole](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html)
- [id_roles_common scenarios_third party](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html)
- [id_roles_providers_create_oidc](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html)
- [API_AssumeRoleWithWebIdentity](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoleWithWebIdentity.html)
- [id_roles_create service linked role](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create-service-linked-role.html)
- [what is access analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)
- [access analyzer policy validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html)
- [access_policies_testing policies](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html)
- [troubleshoot_access denied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
- [API_DecodeAuthorizationMessage](https://docs.aws.amazon.com/STS/latest/APIReference/API_DecodeAuthorizationMessage.html)
- [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [view cloudtrail events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)
- [reference_policies_evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
- [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)
- [example policies s3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-policies-s3.html)
- [id_roles_use_revoke sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html)
- [id_credentials_mfa](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_mfa.html)
- [what is](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html)
- [id_session tags](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html)
- [iam roles for service accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html)
- [pod identities](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)
- [cli configure files](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)
- [troubleshoot](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot.html)
- [conditions kms](https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html)

[Home](../README.md) · [Concepts](aws-iam.md) · [Scenarios and tricky](aws-iam-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-iam.md)
