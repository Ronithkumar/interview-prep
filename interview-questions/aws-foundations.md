# AWS foundations · 35 interview questions

<!-- expanded-subject: aws-foundations -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-foundations.md) · [Scenarios and tricky](aws-foundations-scenarios-and-tricky.md)

Start with AWS Regions, Availability Zones, accounts, access and shared responsibility. Then connect availability, cost, quotas, recovery and operational evidence to real interview decisions. Dedicated service pages expand each major service.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-foundations-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-foundations.md).
- [1. Cloud foundations and infrastructure](#topic-1) · 8 questions · [Basic](#aw102) / [Intermediate](#aw202) / [Advanced](#aw303)
- [2. Accounts, identity and control](#topic-2) · 7 questions · [Basic](#aw107) / [Intermediate](#aw204) / [Advanced](#aw305)
- [3. Core service selection and architecture](#topic-3) · 5 questions · [Basic](#aw109) / [Intermediate](#aw207)
- [4. Reliability, capacity and recovery](#topic-4) · 9 questions · [Basic](#aw112) / [Intermediate](#aw201) / [Advanced](#aw301)
- [5. Operational evidence, cost and reviews](#topic-5) · 6 questions · [Intermediate](#aw205) / [Advanced](#aw306)

<a name="topic-1"></a>
## 1. Cloud foundations and infrastructure

**Basic**

<a name="aw102"></a>
### 1. What is AWS and why use cloud computing?

**Interview answer**

AWS provides computing, storage, networking, databases and other capabilities over service APIs. Instead of buying servers upfront, I can provision capacity when needed and use managed services to reduce maintenance. For example I can deploy a small web application on demand and expand it as usage grows. I still plan security, reliability and costs rather than assuming the cloud handles everything.

**Follow-up — What is the downside?**

Ongoing cost, cloud-specific dependencies and operational responsibility still need management.

*References:* P0 · Documentation-based · [introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html)

<a name="aw103"></a>
### 2. Explain public cloud, private cloud and hybrid cloud.

**Interview answer**

Public cloud services are operated by a provider and offered to many customers, while a private cloud is provisioned for a specific organization. Hybrid cloud connects distinct environments, such as a corporate data center and AWS. I choose based on latency, data location, integration, security and operations. Calling AWS public cloud does not mean every workload is publicly reachable.

**Follow-up — Does hybrid require workloads on both sides?**

Yes, it integrates separate environments rather than simply using the public internet.

*References:* P0 · Documentation-based · [introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html)

<a name="aw104"></a>
### 3. What are IaaS, PaaS and SaaS?

**Interview answer**

IaaS provides infrastructure such as virtual servers while I manage the guest operating system and application. PaaS provides a managed application platform so I maintain less underlying infrastructure. SaaS provides a usable application. For example EC2 offers infrastructure while a managed deployment platform abstracts more operations. I always check the actual service responsibilities instead of relying only on labels.

**Follow-up — Is a managed service responsibility-free?**

No; data, access, application and configuration decisions remain.

*References:* P0 · Documentation-based · [introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html) · [sec shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec-shared-responsibility.html) · [choosing aws compute service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-compute-service.html)

<a name="aw105"></a>
### 4. Explain AWS Regions, Availability Zones and edge locations.

**Interview answer**

A Region is a separate geographic area; an Availability Zone is an isolated infrastructure location within a Region, connected to other zones with fast networking. Edge locations deliver services close to users, for example CloudFront caching. I select a Region for customers and compliance, then distribute the workload across zones for resilience. An edge location is not another general-purpose Region.

**Follow-up — Can a VPC span Regions?**

No; the VPC is regional.

*References:* P0 · Documentation-based · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html) · [availability zones](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) · [Introduction](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)

<a name="aw106"></a>
### 5. What is the shared responsibility model?

**Interview answer**

AWS protects and operates the underlying cloud facilities, hardware and managed infrastructure. The customer secures what they place and configure in the cloud. With EC2 I patch the guest operating system and secure applications; with S3 AWS manages storage infrastructure while I control data access and configuration. The boundary depends on the service, so I review it before deployment.

**Follow-up — Who owns data access decisions?**

The customer, subject to the chosen service and configuration.

*References:* P0 · Documentation-based · [sec shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec-shared-responsibility.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

**Intermediate**

<a name="aw202"></a>
### 6. What is the difference between zonal, regional and global services?

**Interview answer**

Zonal resources are located in an individual zone, such as EC2 instances and EBS volumes. Regional services have a regional scope, often distributing internal capacity across zones. Some services such as IAM and Route 53 have global components. I check each service's documented endpoint, control plane and data plane behavior instead of assuming all global services have no regional dependency.

**Follow-up — Is S3 object data automatically replicated across Regions?**

No; cross-Region replication is an explicit configuration for supported buckets.

*References:* P1 · Documentation-based · [abstract and introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/abstract-and-introduction.html) · [global services](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/global-services.html) · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)

<a name="aw203"></a>
### 7. How do you choose an AWS Region?

**Interview answer**

I consider user latency, legal and data residency requirements, supported services and features, reliability design and total cost. For an India-based workload Hyderabad or Mumbai might be candidates, but I verify region availability, quotas and prices rather than choosing on proximity alone. I also account for traffic to existing services and where recovery data must live.

**Follow-up — What if the preferred Region lacks a needed feature?**

Choose a supported alternative consistent with compliance, or redesign that component.

*References:* P1 · Documentation-based · [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html) · [cost07 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost07-bp02.html)

**Advanced**

<a name="aw303"></a>
### 8. How would you design for a control-plane impairment?

**Interview answer**

The control plane creates and changes resources, while a data plane performs their normal service work, such as processing requests. A control-plane disruption can prevent scaling or configuration changes even when existing traffic works. I prepare healthy capacity and failover controls in advance, and avoid making recovery depend on untested provisioning. I check the documented behavior of each service.

**Follow-up — Does this mean never use Auto Scaling?**

No; use it, but plan sufficient existing capacity for relevant failure cases.

*References:* P1 · Documentation-based · [global services](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/global-services.html) · [abstract and introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/abstract-and-introduction.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

<a name="topic-2"></a>
## 2. Accounts, identity and control

**Basic**

<a name="aw107"></a>
### 9. What is an AWS account and why separate environments?

**Interview answer**

An account provides a security, resource, billing and quota boundary in AWS. I normally separate production, non-production and centralized security accounts so a dev mistake has less impact and ownership is clearer. Teams obtain access through approved roles rather than sharing one administrator. Separate accounts do not remove the need for network, permissions and monitoring controls.

**Follow-up — How are multiple accounts governed?**

Use Organizations and appropriate centralized controls.

*References:* P0 · Documentation-based · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

<a name="aw108"></a>
### 10. What is AWS Organizations?

**Interview answer**

Organizations groups AWS accounts under common management. It enables consolidated billing and lets administrators apply guardrails to account groups called organizational units. In a company I can keep production and development under different control sets and centralize audit requirements. An organization does not grant people access to member resources; individual role permissions still need configuring.

**Follow-up — Does an SCP grant permissions?**

No; it limits what covered principals can do.

*References:* P0 · Documentation-based · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

<a name="basic"></a>
<a name="aw101"></a>
### 11. What do you confirm before changing an AWS workload?

**Interview answer**

I’d establish the account, role, Region and environment, then identify which services and data belong to the workload. That prevents a correct change in the wrong place and helps me judge the impact. I check the caller identity and resolved Region separately, match the resource identifier against the approved change record and only then run the change.

**Follow-up — What if the caller is unexpected?**

Stop; correct the local context and recheck before any change.

*References:* P0 · Documentation-based · [definitions](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)

<a name="aw113"></a>
### 12. What is infrastructure as code in AWS?

**Interview answer**

Infrastructure as code defines the intended cloud resources in reviewed machine-readable files. CloudFormation or Terraform can create and update those resources consistently across environments. I use a reviewed plan, environment-specific configuration and controlled deployment credentials. The benefit is repeatability and auditability, but the definitions don't replace testing, state management or recovery planning.

**Follow-up — Can a plan guarantee the runtime change succeeds?**

No; capacity, permissions and dependency conditions can still change.

*References:* P0 · Documentation-based · [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)

**Intermediate**

<a name="aw204"></a>
### 13. How does an AWS CLI named profile work?

**Interview answer**

A profile selects a named set of CLI configuration and credential sourcing, which can include a Region and an assumed role or sign-in session. Other settings, including environment variables or explicit options, can affect the effective command. I inspect the profile's resolved configuration and use STS caller identity to verify actual account and role before working.

**Follow-up — How do you check Region?**

Use aws configure list for the actual invocation context and explicitly specify the approved Region where applicable.

*References:* P1 · Documentation-based · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) · [cli configure envvars](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-envvars.html) · [cli chap authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html)

**Advanced**

<a name="aw305"></a>
### 14. How do you plan safe cloud account onboarding?

**Interview answer**

I begin with the approved account owner and environment, then use the organization's governed setup for identity, audit logging, network standards, budgets, tags and allowed services. I test baseline permissions and emergency access, plus required service quotas. This makes new workloads consistent without sharing administrator credentials. I document the owner and escalation path before enabling deployments.

**Follow-up — Should a sandbox have unlimited permissions?**

No; use scoped guardrails and spending controls.

*References:* P1 · Documentation-based · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html) · [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html) · [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html)

<a name="aw307"></a>
### 15. How do you handle infrastructure changes across accounts and Regions?

**Interview answer**

I define approved environments explicitly, use separately scoped deployment roles and check caller identity and Region before applying. Infrastructure definitions and state should be isolated by environment. I roll out a small scope first and capture resource IDs and outputs, then compare the desired and observed states. A failure in one account should not trigger uncontrolled changes elsewhere.

**Follow-up — How do you recover from a partial rollout?**

Inspect actual target state; revert or continue only with a compatible, reviewed plan.

*References:* P1 · Documentation-based · [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)

<a name="topic-3"></a>
## 3. Core service selection and architecture

**Basic**

<a name="aw109"></a>
### 16. What is EC2 used for?

**Interview answer**

EC2 provides virtual servers where I control the guest operating system, installed software and application runtime. I select an image, instance type, network and role, then manage patching and health. For example I could run a custom web application with a specific dependency stack. I prefer more managed compute when the workload fits it and the operational savings justify the trade-off.

**Follow-up — Does a new instance inherit a service role automatically?**

Only if configured with an appropriate instance profile.

*References:* P0 · Original on a reported topic · [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html) · [choosing aws compute service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-compute-service.html) · [E54](../research/INTERVIEW-EXPERIENCES.md#e54)

<a name="aw110"></a>
### 17. What is S3 used for?

**Interview answer**

S3 is object storage organized into buckets and object keys. I use it for application assets, artifacts, backups and log files. It is accessed through APIs and is not a shared POSIX file system. Bucket configuration, versioning, lifecycle and permissions depend on workload needs. I keep private data private and choose storage classes and retention deliberately.

**Follow-up — Does a bucket name mean its data is global?**

No; a bucket is created in a Region.

*References:* P0 · Documentation-based · [userguide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/)

<a name="aw111"></a>
### 18. What is a VPC?

**Interview answer**

A VPC is a logically isolated virtual network inside a Region. It has address ranges and subnets, routing and network controls. Each subnet belongs to one Availability Zone; I can create subnets in multiple zones to host a resilient application. I normally separate internet-facing entry points from private application and data tiers and allow only required traffic.

**Follow-up — Does a subnet span Availability Zones?**

No; it belongs to one zone.

*References:* P0 · Documentation-based · [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) · [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

**Intermediate**

<a name="aw207"></a>
### 19. How do you compare EC2, containers and Lambda?

**Interview answer**

EC2 gives control of servers. Managed container services such as ECS and EKS run packaged applications with different orchestration and operational choices. Lambda runs event-triggered code under its service limits without managing servers. I choose by workload runtime, scaling pattern, dependencies, portability and team ownership. A long-running custom service might use containers, while a short event handler may suit Lambda.

**Follow-up — Is serverless always cheapest?**

No; workload volume and resource use determine the cost.

*References:* P1 · Documentation-based · [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html) · [choosing aws compute service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-compute-service.html)

<a name="aw214"></a>
### 20. How would you describe a basic AWS web application design?

**Interview answer**

I start with a regional VPC, public entry through an internet-facing load balancer, private application capacity in multiple zones, and an appropriate managed database or storage service. I add controlled identities, encrypted connections, logs, alarms, backups and pipeline automation. The exact components depend on request volume and data needs. I would verify health, recovery and cost before production.

**Follow-up — Does this require Kubernetes?**

No; choose the simplest compute model meeting requirements.

*References:* P1 · Original on a reported topic · [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html) · [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [choosing aws compute service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-compute-service.html) · [userguide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/) · [E1](../research/INTERVIEW-EXPERIENCES.md#e1)

<a name="topic-4"></a>
## 4. Reliability, capacity and recovery

**Basic**

<a name="aw112"></a>
### 21. What does elasticity mean compared with scalability?

**Interview answer**

Scalability is the ability to handle increased workload by adding or improving resources. Elasticity means adjusting those resources as demand changes, including scaling down after a spike. For example an Auto Scaling group can add instances when the application is busy and remove them when demand drops. Scaling policies, application bottlenecks and quotas decide whether that actually works.

**Follow-up — Can scaling solve a slow database query?**

Not automatically; diagnose the bottleneck first.

*References:* P0 · Documentation-based · [introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)

**Intermediate**

<a name="intermediate"></a>
<a name="aw201"></a>
### 22. Why use multiple Availability Zones?

**Interview answer**

They let me distribute capacity across distinct failure domains inside a Region. I still need routing and enough healthy capacity when one zone is impaired. For example an Application Load Balancer routes to healthy application targets in separate zones, but a single-zone database could still break both. I check the entire request path and test failure recovery.

**Follow-up — Is two instances in one zone enough?**

No; they share the same zonal failure boundary.

*References:* P1 · Documentation-based · [availability zones](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)

<a name="aw206"></a>
### 23. What are service quotas and how do you manage them?

**Interview answer**

Service quotas are limits such as the amount of a resource or API activity allowed within a particular scope. Some can be increased after a request while others are fixed. I track current usage and required headroom in each relevant account and Region, including recovery locations. A quota approval does not reserve physical compute capacity.

**Follow-up — Can I assume all accounts have identical quotas?**

No; check the applied values separately.

*References:* P1 · Documentation-based · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html) · [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html)

<a name="aw208"></a>
### 24. What is high availability versus disaster recovery?

**Interview answer**

High availability keeps a workload serving through expected component failures, such as a host or zone loss. Disaster recovery prepares to restore business service after a major disruption. For example multiple app zones improve availability, while recoverable backups and a tested recovery Region address larger failures. Both must cover data, traffic, security and dependencies, not only compute.

**Follow-up — Can multi-AZ replace backup?**

No; it won't recover a previous state after corruption or accidental deletion.

*References:* P1 · Documentation-based · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="aw209"></a>
### 25. Explain RTO and RPO.

**Interview answer**

Recovery Time Objective is the business target for how quickly service must be restored. Recovery Point Objective is the acceptable amount of recent data loss measured in time. If the target is 30 minutes recovery and five minutes data loss, I select backups or replication and a recovery strategy that can meet both, then validate through exercises.

**Follow-up — Are these guaranteed by a disaster recovery product?**

No; they are objectives, which the end-to-end workload must demonstrate.

*References:* P1 · Documentation-based · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

**Advanced**

<a name="advanced"></a>
<a name="aw301"></a>
### 26. What would justify a second Region?

**Interview answer**

I’d compare recovery objectives and regional dependencies with the cost and complexity of replication, data consistency and operational testing. If required regional-outage recovery cannot be met through a single Region and recoverable backups, I consider a second Region. I check data laws, service availability, quota, identity and failover readiness rather than copying infrastructure alone.

**Follow-up — What if the business only requires handling a zone loss?**

Multi-AZ within one Region may be sufficient.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [cost07 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost07-bp02.html)

<a name="aw302"></a>
### 27. Explain backup and restore, pilot light, warm standby and active-active.

**Interview answer**

Backup and restore rebuilds service from stored recovery points. Pilot light keeps core data or components ready and starts remaining capacity when needed. Warm standby keeps a smaller functional environment running and scales it up during recovery. Active-active serves traffic from multiple locations normally. The faster strategies usually require greater cost and operations; I measure actual recovery time rather than relying on labels.

**Follow-up — Which is best?**

The least complex strategy verified to meet RTO, RPO and other business constraints.

*References:* P1 · Documentation-based · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)

<a name="aw304"></a>
### 28. How do you prevent a cloud incident from spreading?

**Interview answer**

I separate workloads by account, Region or zone where appropriate, restrict access and reduce shared dependencies. I also limit deployment scope, stage changes and monitor each segment independently. For example a bad development rollout should not have permission to modify production. I test whether failures stay within expected boundaries, because shared data stores and routes can defeat isolation.

**Follow-up — Does separation mean no shared services?**

No; shared services need deliberate availability, permissions and ownership.

*References:* P1 · Documentation-based · [abstract and introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/abstract-and-introduction.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)

<a name="aw308"></a>
### 29. How do you plan capacity when a Region or zone fails?

**Interview answer**

I estimate demand remaining after failure and confirm surviving application, network, database and dependency capacity. I check quota headroom and actual capacity strategy separately in every recovery location. Then I exercise a representative failover load and measure whether targets meet latency and error objectives. I account for increased retries and recovery work as well as normal traffic.

**Follow-up — Is a larger quota enough?**

No; capacity availability, configuration and application performance still matter.

*References:* P1 · Documentation-based · [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html) · [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

<a name="topic-5"></a>
## 5. Operational evidence, cost and reviews

**Intermediate**

<a name="aw205"></a>
### 30. How do CloudTrail, CloudWatch and AWS Health differ?

**Interview answer**

CloudTrail records supported AWS API activity and helps identify who changed a resource. CloudWatch monitors service or application metrics, logs and alarms. AWS Health shows AWS service events, including events affecting the account. During an incident I combine all three: what changed, what impact occurred and whether AWS reported an infrastructure event.

**Follow-up — Does CloudTrail automatically show every application log?**

No; application logs need their own logging pipeline.

*References:* P1 · Documentation-based · [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html) · [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html) · [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html)

<a name="aw210"></a>
### 31. How do AWS Budgets, Cost Explorer and Cost Anomaly Detection differ?

**Interview answer**

Budgets compare spending or usage to defined targets and can notify owners. Cost Explorer helps analyze historical spending and forecast trends. Cost Anomaly Detection highlights unusual spend patterns and possible drivers. I combine these to spot unexpected charges and identify where they come from. Billing data can lag, so I do not treat alerts as real-time spending caps.

**Follow-up — Can budgets perform actions?**

Some configured budget actions can apply specific controls; don't assume every budget stops all usage.

*References:* P1 · Documentation-based · [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html) · [ce what is](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [manage ad](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)

<a name="aw211"></a>
### 32. How do tags support cloud management?

**Interview answer**

Tags attach key-value labels to supported resources, such as environment, application and owner. I use consistent tags for inventory, operations and cost reporting; eligible cost-allocation tags need activation before they can appear in billing views. A tag is not a security boundary by itself and may not cover every charge. Automation should detect resources missing mandatory tags.

**Follow-up — Why isn't a tag enough to identify production?**

Tags can be wrong; also confirm account, Region and resource identity.

*References:* P1 · Documentation-based · [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html) · [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html)

<a name="aw212"></a>
### 33. Compare On-Demand, Savings Plans, Reserved Instances and Spot.

**Interview answer**

On-Demand avoids long-term commitment and suits uncertain usage. Savings Plans commit to a usage amount per hour for eligible compute discounts; Reserved Instances offer billing discounts under their specific terms and attributes. Spot uses spare capacity at reduced prices but can be interrupted. I use stable measured demand to justify commitments and interruption-tolerant workloads for Spot.

**Follow-up — Do savings commitments guarantee capacity?**

Not generally; distinguish billing discounts from actual capacity reservation.

*References:* P1 · Documentation-based · [instance purchasing options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html)

<a name="aw213"></a>
### 34. What is the Well-Architected Framework?

**Interview answer**

It is AWS guidance for evaluating workloads across operational excellence, security, reliability, performance efficiency, cost optimization and sustainability. I use it to ask whether a design meets business targets and whether trade-offs are documented. For example a low-cost single-zone development system might be acceptable even when production needs zone redundancy. It is a review method, not a certification that everything works.

**Follow-up — Must every workload maximize every pillar?**

No; document risk and business trade-offs.

*References:* P1 · Documentation-based · [definitions](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html) · [definitions](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)

**Advanced**

<a name="aw306"></a>
### 35. How do you reduce cloud cost without weakening reliability?

**Interview answer**

I locate the largest charges by service, account, Region and usage type, then relate them to actual workload demand. I rightsize validated resources, remove confirmed orphaned assets through approved changes and choose suitable pricing models. I retain necessary recovery capacity and security logs. I monitor both cost and service-level metrics after changes to detect hidden trade-offs.

**Follow-up — Would you delete unused backups by default?**

No; retention and recovery requirements must be confirmed.

*References:* P1 · Documentation-based · [ce what is](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) · [cost07 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost07-bp02.html) · [instance purchasing options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html)

## Quick revision

- [What is AWS and why use cloud computing?](#aw102) · [What is the difference between zonal, regional and global services?](#aw202) · [How would you design for a control-plane impairment?](#aw303)
- [What is an AWS account and why separate environments?](#aw107) · [How does an AWS CLI named profile work?](#aw204) · [How do you plan safe cloud account onboarding?](#aw305)
- [What is EC2 used for?](#aw109) · [How do you compare EC2, containers and Lambda?](#aw207)
- [What does elasticity mean compared with scalability?](#aw112) · [Why use multiple Availability Zones?](#aw201) · [What would justify a second Region?](#aw301)
- [How do CloudTrail, CloudWatch and AWS Health differ?](#aw205) · [How do you reduce cloud cost without weakening reliability?](#aw306)

## References

Official technical references reviewed in this chapter.

- [definitions](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [availability zones](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html)
- [rel_fault_isolation_multiaz_region_system](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)
- [configure subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
- [introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html)
- [aws regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)
- [abstract and introduction](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/abstract-and-introduction.html)
- [sec shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec-shared-responsibility.html)
- [rel shared responsibility](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel-shared-responsibility.html)
- [cli chap configure](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html)
- [cli configure envvars](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-envvars.html)
- [cli configure endpoints](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-endpoints.html)
- [cli chap authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-authentication.html)
- [aws account management and separation](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/aws-account-management-and-separation.html)
- [orgs_manage_policies_scps](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [userguide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/)
- [choosing aws compute service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-compute-service.html)
- [rel13](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13.html)
- [disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)
- [rel01 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel01-bp02.html)
- [budgets best practices](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)
- [manage ad](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)
- [cost07 bp02](https://docs.aws.amazon.com/wellarchitected/latest/framework/cost07-bp02.html)
- [aws health account views](https://docs.aws.amazon.com/health/latest/ug/aws-health-account-views.html)
- [view cloudtrail events console](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events-console.html)
- [viewing resource details](https://docs.aws.amazon.com/resource-explorer/latest/userguide/viewing-resource-details.html)
- [definitions](https://docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html)
- [ce what is](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
- [cost alloc tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html)
- [instance purchasing options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html)
- [case management](https://docs.aws.amazon.com/awssupport/latest/user/case-management.html)
- [what is amazon vpc](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [working with az ids](https://docs.aws.amazon.com/ram/latest/userguide/working-with-az-ids.html)
- [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)
- [Introduction](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html)
- [WhatIsCloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
- [Welcome](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)
- [intro](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html)
- [global services](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/global-services.html)

[Home](../README.md) · [Concepts](aws-foundations.md) · [Scenarios and tricky](aws-foundations-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-foundations.md)
