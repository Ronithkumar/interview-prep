# AWS EC2, EBS and AMIs · 37 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-ec2.md) · [Concepts](aws-ec2.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Instance reachability, operating-system and application health](#topic-1) · 16 questions · [Scenarios](#ec401) / [Tricky questions](#ec502)
- [2. EBS attachment, storage growth and recovery](#topic-2) · 13 questions · [Scenarios](#ec408) / [Tricky questions](#ec503)
- [3. Image release, encrypted sharing and bootstrap](#topic-3) · 4 questions · [Scenarios](#ec413) / [Tricky questions](#ec501)
- [4. Cost, capacity and purchasing](#topic-4) · 4 questions · [Scenarios](#ec417) / [Tricky questions](#ec512)

<a name="topic-1"></a>
## 1. Instance reachability, operating-system and application health

**Scenarios**

<a name="ec401"></a>
### 1. An instance is unreachable after a kernel update. What next?

**Situation and task**

A maintenance window ended with unreachable application/SSH. Confirm instance identity, affected scope, recent kernel changes and protected recovery point.

**Action**

I’d compare status checks, console output and boot evidence. For a guest boot regression I’d launch a known-good replacement and recover data from a protected copy. Determine whether the old host can still write before switching stateful workloads; use authorized recovery procedure.

**Result to verify**

Verify mounts, application reads and a controlled transaction. Compare status checks and user-facing recovery.

**Rollback boundary**

Keep old volume and instance isolated until replacement passes checks. Switch traffic back only to a healthy compatible target.

**Follow-up — Do failed SSH attempts prove the kernel is broken?**

No; system, guest and reachability checks establish the differing hypotheses.

**Prevent recurrence**

Rehearse restore before future patch waves and canary kernel upgrades.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec401)

*References:* P0 · Original scenario · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [get console output](https://docs.aws.amazon.com/cli/latest/reference/ec2/get-console-output.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec402"></a>
### 2. EC2 system status check fails. What would you do?

**Situation and task**

An instance has a failed system check and affected traffic. Identify if other replicas can safely serve and whether data is protected.

**Action**

Inspect exact failed checks, AWS Health events and affected workload. Underlying host fault may resolve through AWS recovery; for eligible workloads an approved recovery or replacement path may be appropriate. Preserve temporary data if accessible before considering stop/start, and never blindly terminate stateful host.

**Result to verify**

Verify system and instance checks, replacement health and original user transaction.

**Rollback boundary**

Abort disruptive operation if backups, capacity or writer ownership are uncertain.

**Follow-up — Does reboot always fix AWS host failure?**

No; it may not move the instance to different hardware.

**Prevent recurrence**

Use alerts on exact status check dimensions and tested protected replacements.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec402)

*References:* P0 · Original scenario · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html) · [ec2 instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html)

<a name="ec403"></a>
### 3. EC2 has a public IP and an allowed security group rule but SSH times out. What next?

**Situation and task**

A known approved SSH path times out. Confirm actual source, intended instance and current address rather than opening access broadly.

**Action**

Inspect system/instance status, correct public/private path, route and gateway design, source-specific security group, network ACL return path and guest firewall/listener if alternate access exists. Compare healthy instance in same expected topology. Change only the proven narrow rule or configuration.

**Result to verify**

Test approved source connection and ensure unauthorized source remains disallowed.

**Rollback boundary**

Revert unauthorized exposure or restore previous rule if other controls become weaker.

**Follow-up — Does a security group inbound rule prove a public network path exists?**

No; address, routing, ACLs and guest listener also matter.

**Prevent recurrence**

Keep documented management path and negative access checks.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec403)

*References:* P0 · Original scenario · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [VPC_SecurityGroups](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_SecurityGroups.html) · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [E65](../research/INTERVIEW-EXPERIENCES.md#e65) · [E66](../research/INTERVIEW-EXPERIENCES.md#e66)

<a name="ec404"></a>
### 4. SSH reaches the server but returns Permission denied (publickey). How do you isolate it?

**Situation and task**

Network path responds but OS authentication fails. Record correct instance identity, AMI login user and intended key without exposing private material.

**Action**

Check login user, local key permissions and approved public-key identity; use an existing authorized Session Manager session or other recovery access to inspect guest account, authorized_keys ownership and SSH authentication logs. Restore only approved access, retaining host-key validation and audit trail.

**Result to verify**

Verify intended user's login and existing access controls without disclosing key material.

**Rollback boundary**

Remove unauthorized key entries or revert an unsafe SSH config if attempted correction fails.

**Follow-up — Would opening port 22 to the world fix a public-key failure?**

No; authentication is already the active failing layer.

**Prevent recurrence**

Prefer scoped managed sessions and documented key recovery.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec404)

*References:* P0 · Original scenario · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

<a name="ec405"></a>
### 5. Session Manager doesn't list the private EC2 instance. What do you check?

**Situation and task**

A private instance should be managed, but the console does not list it as online. Identify account, Region, expected role and known agent health.

**Action**

Check managed-node inventory, SSM Agent installation/version/service, required role policy and network endpoint/DNS connectivity for the current Region and agent requirements. Review authorized console evidence or existing access; correct the smallest missing prerequisite instead of opening public SSH by default.

**Result to verify**

Verify managed-node online status and an authorized session with correct identity and logging configuration.

**Rollback boundary**

Revert an overbroad role grant or unnecessary network exposure, and retain previous recovery path.

**Follow-up — Does a running EC2 instance automatically become a managed SSM node?**

No; agent, role, connectivity and registration conditions matter.

**Prevent recurrence**

Bake agent configuration, verify roles and endpoint connectivity during instance bootstrap.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec405)

*References:* P0 · Original scenario · [session manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html) · [troubleshooting managed nodes](https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-managed-nodes.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [describe instance information](https://docs.aws.amazon.com/cli/latest/reference/ssm/describe-instance-information.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

<a name="ec406"></a>
### 6. EC2 is Running and status checks pass but the API returns errors. How do you troubleshoot?

**Situation and task**

Basic infrastructure checks are healthy, yet users report application errors. Determine affected operation, traffic path and deploy version.

**Action**

Check application health and logs, listener, guest resource metrics and downstream dependencies via an approved management path. Compare user-facing request with authorized local read and historical telemetry. Correct the first confirmed application/config regression or restore a known-good compatible release.

**Result to verify**

Verify a representative client transaction and latency/error trend, not only EC2 status.

**Rollback boundary**

Restore previous release or configuration if error rate or data compatibility worsens.

**Follow-up — Do instance checks inspect HTTP business logic?**

No.

**Prevent recurrence**

Add end-to-end health checks and application telemetry independent of infrastructure status.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec406)

*References:* P0 · Original scenario · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec407"></a>
### 7. CPU is sustained at 100% and latency increases on an EC2 host. How do you diagnose it?

**Situation and task**

A service degrades during high CPU utilization. Identify workload changes and instance type, compare other replicas and establish CPU history.

**Action**

Use CloudWatch CPU data for exact instance/time and approved guest process/thread sampling. For burstable instances compare CPU credits and mode. Correlate with deploy, traffic and dependency behavior. Tune or revert confirmed workload regression; evaluate compatible capacity change only after measuring.

**Result to verify**

Verify process CPU, credit behavior if applicable and service performance under representative demand.

**Rollback boundary**

Undo a harmful configuration or sizing change if latency, cost or error thresholds fail.

**Follow-up — Does high average CPU always show one process at fault?**

No; use guest sampling and compare baseline.

**Prevent recurrence**

Alert on sustained utilization and credits, load-test before sizing commitments.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec407)

*References:* P0 · Original scenario · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec415"></a>
### 8. A burstable EC2 instance becomes slow during sustained demand. How do you isolate credit exhaustion?

**Situation and task**

Latency rises after long periods of load on a known burstable instance. Confirm credit mode and workload timeline.

**Action**

Compare CPUUtilization, CPUCreditBalance and applicable surplus credit metrics with guest process load. Distinguish Standard-mode constraints from Unlimited-mode cost risk and application dependency bottleneck. Test a suitable non-burstable type or workload change under approved process rather than switching blindly.

**Result to verify**

Repeat representative load and compare CPU, latency, credit/cost behavior.

**Rollback boundary**

Restore former verified capacity if performance or cost exceeds thresholds.

**Follow-up — Does zero credit balance always mean the server cannot burst?**

No; Unlimited mode behaves differently and may incur surplus charges.

**Prevent recurrence**

Size sustained CPU work from measurements and alert on credit/cost trends.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec415)

*References:* P0 · Original scenario · [burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [pricing](https://aws.amazon.com/ec2/pricing/) · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec418"></a>
### 9. A new EC2 instance cannot read from S3 although the expected role is attached. How do you diagnose from the host?

**Situation and task**

Bootstrap or workload AWS API access fails. Confirm application identity and exact AccessDenied or credential retrieval error.

**Action**

From approved isolated guest management path inspect selected role/profile and SDK credential-provider behavior without dumping credentials; use STS caller identity from actual workload environment if authorized. Check metadata settings, SDK support and effective permission/resource conditions. Correct narrow role or workload configuration only after confirming principal.

**Result to verify**

Test intended read and a negative unauthorized action using correct identity.

**Rollback boundary**

Undo broad permissions or insecure metadata downgrade; retain least privilege.

**Follow-up — Does role attachment prove app uses those credentials?**

No; credential chain may select another configured identity.

**Prevent recurrence**

Use instance roles, supported SDK and explicit permission tests in deploy preflight.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec418)

*References:* P0 · Original scenario · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [instancedata data retrieval](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

**Tricky questions**

<a name="ec502"></a>
### 10. If EC2 is running, does that mean I can SSH into it?

**Interview answer**

No. Running is the instance lifecycle state. SSH requires a reachable network path, functional guest daemon, correct login identity and authentication. Even passing infrastructure and instance status checks cannot establish all those conditions. I use the exact symptom to choose whether to inspect reachability, OS startup or authentication.

**Follow-up — What if the connection immediately says Permission denied?**

Investigate the correct OS user and credentials; reachability is likely established.

*References:* P1 · Original on a reported topic · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec508"></a>
### 11. Is an IAM role on EC2 the same thing as SSH administrator access?

**Interview answer**

No. An instance role provides AWS API credentials with scoped authorization; SSH access authenticates an operating-system user. Either can be configured independently. Session Manager combines AWS authorization and managed guest prerequisites but still follows its access model. I avoid confusing broad AWS permissions with guest access rights.

**Follow-up — Does attaching AdministratorAccess necessarily fix SSH login?**

No; it does not repair the guest's login credentials or network path.

*References:* P1 · Documentation-based · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html)

<a name="ec509"></a>
### 12. Does requiring IMDSv2 remove all metadata security risks?

**Interview answer**

No. Token requirements provide a stronger metadata-access mechanism, but an authorized or compromised workload may still access metadata according to its configured network and permissions. I combine metadata settings with scoped role policies, workload isolation and supported SDK behavior. I never print or share credentials returned by metadata.

**Follow-up — Should I make metadata tokens optional when one workload fails?**

Not as a default; investigate SDK or hop-limit support and seek an approved compatible remediation.

*References:* P1 · Documentation-based · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [instancedata data retrieval](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

<a name="ec510"></a>
### 13. If CloudWatch shows low CPU, can memory or disk pressure be ruled out?

**Interview answer**

No. Standard EC2 CPU data is not OS memory, filesystem capacity or application latency telemetry. A slow application may wait on I/O, external services, locks or memory. I compare guest-level monitoring and relevant storage/network metrics against user-facing failures instead of changing the instance size solely from CPU.

**Follow-up — Does EC2 publish Linux filesystem free space automatically in its default metrics?**

Generally no; use an agent or suitable guest telemetry.

*References:* P1 · Original on a reported topic · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec511"></a>
### 14. Does ALB target health or an EC2 status check prove every API works?

**Interview answer**

No. Each health check verifies its defined scope; infrastructure checks concern the host and guest reachability, while a load balancer typically checks an expected endpoint. A broken dependency or business transaction can still fail. I verify a representative user operation and telemetry across the relevant service path.

**Follow-up — What additional signal do I want after a deployment?**

Real transaction result, running version, error and latency trends.

*References:* P1 · Documentation-based · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html)

<a name="ec513"></a>
### 15. Does a public IP guarantee that a server is reachable from the internet?

**Interview answer**

No. The traffic also needs an appropriate route and network path, security group rules, network ACL behavior and actual guest listener. A public address is only one prerequisite. I trace the approved source and destination, then test a bounded connection to avoid opening unnecessary access.

**Follow-up — Can private workloads access AWS services without public IPs?**

Yes, through supported private endpoints or other approved connectivity designs depending on service.

*References:* P1 · Original on a reported topic · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [VPC_SecurityGroups](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_SecurityGroups.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [E65](../research/INTERVIEW-EXPERIENCES.md#e65)

<a name="ec517"></a>
### 16. Does an instance recovery action repair guest software bugs?

**Interview answer**

No. EC2 recovery capabilities can address supported infrastructure impairment, but a bad kernel, filesystem or application configuration may still remain. I classify system versus guest and application failure before relying on automated recovery. A known-good compatible image or configuration rollback may be necessary.

**Follow-up — Why should I examine console output for a failed boot?**

It provides evidence from startup even when the normal remote login is unavailable.

*References:* P1 · Documentation-based · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html)

<a name="topic-2"></a>
## 2. EBS attachment, storage growth and recovery

**Scenarios**

<a name="ec408"></a>
### 17. A guest volume is full and the application cannot write logs. What is the safe fix?

**Situation and task**

Write failures affect the application. Determine exact filesystem and whether blocks or inodes are exhausted; avoid deleting evidence.

**Action**

Inspect df -hT, df -i and filesystem/volume identity, then use scoped usage checks considering I/O load. Determine whether logs, open-deleted files or other data caused pressure. Use approved retention or growth plan; if resizing EBS, modify the verified volume then expand the matching guest filesystem according to its type.

**Result to verify**

Verify filesystem blocks/inodes, new writes, original application function and monitoring.

**Rollback boundary**

Stop if volume or filesystem identity is uncertain; use backup/approved recovery rather than blind destructive actions.

**Follow-up — Does increasing EBS size instantly increase filesystem free space?**

No; guest layout may need expansion.

**Prevent recurrence**

Set disk/inode alarms, log retention and volume growth procedure.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec408)

*References:* P0 · Original scenario · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html) · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [describe volumes](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec409"></a>
### 18. EBS size was increased but the operating system still shows the old disk capacity. How do you resolve it?

**Situation and task**

A planned volume expansion finished or is underway, but the mounted filesystem has not grown. Confirm exact target and backup before mutation.

**Action**

Inspect modification state, block device identity and partition/LVM/filesystem sizes. Use the supported guest expansion procedure only for the verified filesystem and layout; the operation may differ for XFS, ext4 and LVM. Never create a new filesystem over the existing data.

**Result to verify**

Verify expanded block size and filesystem capacity plus safe app writes.

**Rollback boundary**

Pause if names or layout disagree, use snapshot-backed supervised recovery if needed.

**Follow-up — Should mkfs be used to enlarge an existing mounted filesystem?**

No; formatting can destroy data.

**Prevent recurrence**

Document separate provider and guest expansion steps and verify each.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec409)

*References:* P0 · Original scenario · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html) · [describe volumes modifications](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes-modifications.html) · [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)

<a name="ec410"></a>
### 19. An EBS volume cannot attach to a replacement instance. Why?

**Situation and task**

A recovery volume is present but attach fails. Identify volume state, AZ, target identity and any existing owner.

**Action**

Check whether instance and volume share the same AZ, volume attachment/state, applicable type and attachment constraints and exact API error. If the old instance may still write, coordinate fencing before reattaching; use a new restored volume in target AZ if needed. Avoid force-detach guesses.

**Result to verify**

Confirm intended attachment, stable device identity, approved mount and application recovery.

**Rollback boundary**

Do not attach a second writer or destroy prior data when ownership is uncertain.

**Follow-up — Can a cross-AZ restore help?**

Yes; create a compatible volume from snapshot in target AZ.

**Prevent recurrence**

Record AZ and attachment constraints in provisioning templates and recovery drills.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec410)

*References:* P0 · Original scenario · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [ebs volumes multi](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes-multi.html) · [describe volumes](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html)

<a name="ec411"></a>
### 20. A restored disk is attached but appears empty or is mounted at the wrong path. What next?

**Situation and task**

After recovery, app sees unexpected data. Preserve both old and restored volumes; determine the exact path it reads.

**Action**

Compare volume ID, NVMe mapping, filesystem UUID, partition layout and intended mount path. Check snapshot identity and recovery timestamp. Inspect read-only where appropriate; if fstab or mount mapping is wrong, correct the verified mapping in approved maintenance. Do not format an apparently blank device before identity verification.

**Result to verify**

Verify expected filesystem identity, existing files/database recovery and application transaction.

**Rollback boundary**

Restore prior approved mapping or isolate restored copy if data content is inconsistent.

**Follow-up — Can a changed NVMe device name explain mounting the wrong disk?**

Yes; use verified volume identity instead of device-order assumptions.

**Prevent recurrence**

Use stable filesystem identifiers, volume tags and restore checks.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec411)

*References:* P0 · Original scenario · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

<a name="ec412"></a>
### 21. A workload is slow after restoring from an EBS snapshot. How do you investigate?

**Situation and task**

The new service passes status checks but cold-read latency is elevated after restore. Identify workload I/O and expected performance.

**Action**

Compare EBS latency/queue and throughput metrics, volume type/provisioned performance, instance EBS capacity and application caches. Snapshot block initialization may contribute to cold-read latency. Consider approved initialization or fast snapshot restore approach if suitable, and compare observed improvement.

**Result to verify**

Verify workload latency at representative demand and volume performance over time.

**Rollback boundary**

Revert traffic to verified healthy compatible capacity if recovery objectives cannot be met.

**Follow-up — Does slow first read prove the volume is defective?**

No; snapshot initialization is one competing hypothesis.

**Prevent recurrence**

Plan initialization and restore-time objectives; test recovery load, not only attach success.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec412)

*References:* P0 · Original scenario · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs fast snapshot restore](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-fast-snapshot-restore.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)

<a name="ec414"></a>
### 22. An encrypted volume restore fails after a KMS policy change. How do you proceed?

**Situation and task**

Disaster recovery cannot create or attach an encrypted volume. Verify backup state, key ID and caller identity.

**Action**

Inspect exact volume/snapshot and KMS failure records with authorized key owner, check Region, key state and required permissions/grants. Restore narrowly scoped approved access or use a protected compatible recovery copy if available. Never disable encryption or generate broad wildcards to bypass policy.

**Result to verify**

Validate actual restored encrypted volume and application recovery with intended principal.

**Rollback boundary**

Undo unintended permission expansion and stop if recovery key ownership remains uncertain.

**Follow-up — Does changing a volume's KMS key policy automatically decrypt it?**

No; encryption remains and key authorization governs use.

**Prevent recurrence**

Test backups with recovery roles and protect critical key availability.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec414)

*References:* P0 · Original scenario · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

**Tricky questions**

<a name="ec503"></a>
### 23. Will a reboot delete data stored on an instance store volume?

**Interview answer**

A normal reboot usually retains instance store data while stopping, hibernating or terminating an instance does not. Underlying drive or host failures can also lose the data. I treat instance store as temporary and rebuildable regardless of reboot behavior; important data must be protected elsewhere.

**Follow-up — Does creating an AMI capture instance store contents for recovery?**

Not as durable EBS snapshot data in an EBS-backed AMI; explicitly protect necessary data.

*References:* P1 · Documentation-based · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html) · [ec2 instance reboot](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-reboot.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html)

<a name="ec504"></a>
### 24. Does an EBS snapshot capture RAM and unflushed application writes?

**Interview answer**

No. It captures persisted block data at a point in time, not memory or unflushed application buffers. A crash-consistent snapshot may require filesystem or database recovery. For critical data I use an application-consistent backup procedure, coordinate related volumes and test actual recovery.

**Follow-up — Would pausing writes and flushing data improve consistency?**

Yes when supported by the application backup procedure; coordinate rather than improvise.

*References:* P1 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html) · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)

<a name="ec505"></a>
### 25. Does deleting an earlier snapshot make every later incremental snapshot unusable?

**Interview answer**

No, AWS manages block references for retained snapshots. A later snapshot can restore its complete captured volume state even though only changed blocks were stored incrementally. A deletion may change storage charges or be blocked for image dependencies; never delete based solely on age without approved retention and recovery checks.

**Follow-up — Why might allocated snapshot storage not fall by the expected amount?**

Blocks still referenced by retained snapshots remain.

*References:* P1 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)

<a name="ec506"></a>
### 26. Can an EC2 instance attach an EBS volume directly from a different Region or AZ?

**Interview answer**

No. A normal attachment requires a volume in the same AZ as the instance. To recover in another AZ, create a new volume from a suitable snapshot; another Region generally requires first copying the snapshot or using an approved backup workflow. Verify encryption and application consistency before mounting.

**Follow-up — Is an EBS snapshot itself tied to one AZ?**

No; snapshots are Region resources usable to create volumes in an eligible AZ in that Region.

*References:* P1 · Documentation-based · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs copy snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html)

<a name="ec507"></a>
### 27. Does modifying EBS capacity automatically resize ext4 or XFS in Linux?

**Interview answer**

No. Provider volume size, block partition or LVM level and mounted filesystem size are separate. Some environments automatically grow parts of the layout, but I verify the actual device and filesystem before using a supported expansion method. Formatting the disk is never an ordinary expansion step.

**Follow-up — What evidence distinguishes block size from filesystem capacity?**

Compare lsblk output and the mounted filesystem reported by df -hT.

*References:* P1 · Documentation-based · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

<a name="ec515"></a>
### 28. Will increasing EBS provisioned IOPS always make application requests faster?

**Interview answer**

No. The instance's aggregate EBS capacity, request size, queueing and application dependencies can be bottlenecks. Raising IOPS may add cost without affecting latency. I use storage and application measurements, test a targeted change and ensure the instance supports the chosen performance.

**Follow-up — Can throughput be limiting even when IOPS are low?**

Yes; larger requests can consume available throughput before the IOPS ceiling.

*References:* P1 · Documentation-based · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [provisioned iops](https://docs.aws.amazon.com/ebs/latest/userguide/provisioned-iops.html)

<a name="ec518"></a>
### 29. Does a successful EBS snapshot lifecycle policy guarantee disaster recovery?

**Interview answer**

No. The backup may not cover the required application data, preserve consistency, meet recovery-time requirements or retain accessible encryption keys. I validate restore in a controlled environment and test actual application behavior. Backup success is necessary but is not sufficient to demonstrate recoverability.

**Follow-up — What would prove the recovery point is useful?**

An authorized restored service or validated data recovery meeting the agreed objective.

*References:* P1 · Documentation-based · [snapshot lifecycle](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-lifecycle.html) · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

<a name="topic-3"></a>
## 3. Image release, encrypted sharing and bootstrap

**Scenarios**

<a name="ec413"></a>
### 30. A shared encrypted AMI is visible but the target AWS account cannot launch it. What do you check?

**Situation and task**

Cross-account deployment fails. Confirm intended account/Region, exact AMI and error, including asynchronous launch failures.

**Action**

Verify AMI launch permission, compatible type and Region, KMS key identity/state and approved permissions for any encrypted backing snapshots. Normal shared AMI launch does not require separately sharing its snapshots; copy or direct restore is a different operation. Work with the key owner for narrowly scoped access, never public image sharing.

**Result to verify**

Launch only in approved sandbox using intended principal, verify boot and application without expanding unrelated access.

**Rollback boundary**

Revert unintended permissions and retain tested prior approved image.

**Follow-up — Can default AWS-managed KMS keys enable direct cross-account sharing of encrypted backing snapshots?**

No; use suitable customer-managed key and authorized access.

**Prevent recurrence**

Test shared AMI launch with target identity and document encryption/key requirements.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec413)

*References:* P0 · Original scenario · [sharingamis explicit](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sharingamis-explicit.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [describe image attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-image-attribute.html) · [E66](../research/INTERVIEW-EXPERIENCES.md#e66)

<a name="ec416"></a>
### 31. An approved AMI launch works but bootstrap configuration is missing. How do you troubleshoot?

**Situation and task**

A new instance starts and status checks pass but required application files/configuration are absent.

**Action**

Confirm intended template version and user-data expectations, inspect appropriate cloud-init or bootstrap logs and command exit evidence. Compare network dependencies, package sources, permissions and image state. Rebuild a tested image or fix bootstrap safely; do not paste secrets into user data or rerun side-effectful scripts blindly.

**Result to verify**

Verify actual config, version, service state and representative transaction.

**Rollback boundary**

Restore prior tested template or keep new host out of traffic if validation fails.

**Follow-up — Does passing EC2 status prove cloud-init succeeded?**

No.

**Prevent recurrence**

Make bootstrap observable and idempotent; pin dependencies and test clean launches.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec416)

*References:* P0 · Original scenario · [user data](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html) · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)

**Tricky questions**

<a name="ec501"></a>
### 32. Does an AMI recreate the full service?

**Interview answer**

No. Identity, networking, external data, secrets and routing need their own configuration. The AMI gives me a machine starting point, not a complete service definition or proof of recovery. For any production restore I also need compatible launch settings, application data, permissions and a tested way to route clients.

**Follow-up — What do you record besides the image ID?**

Launch template/configuration version, data recovery points and dependency requirements.

*References:* P1 · Documentation-based · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html)

<a name="ec514"></a>
### 33. Can encrypted EBS data be shared with another account just by sharing a snapshot ID?

**Interview answer**

No. Standalone snapshot sharing needs explicit authorized snapshot permissions and appropriate customer-managed KMS key access. A shared AMI launch has a different snapshot permission flow. I verify the exact operation and recipient account before changing permissions and avoid public shares.

**Follow-up — Can snapshots encrypted with the default AWS-managed EBS key be shared directly across accounts?**

No; use an approved encrypted copy with a suitable customer-managed key.

*References:* P1 · Original on a reported topic · [ebs modifying snapshot permissions](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modifying-snapshot-permissions.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [sharingamis explicit](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sharingamis-explicit.html) · [E66](../research/INTERVIEW-EXPERIENCES.md#e66)

<a name="topic-4"></a>
## 4. Cost, capacity and purchasing

**Scenarios**

<a name="ec417"></a>
### 34. The monthly EC2 bill rises after shutting down several servers. How would you investigate?

**Situation and task**

The visible compute fleet is smaller but billing remains high. Compare billing periods and actual service line items to avoid assuming compute alone.

**Action**

Check whether instances are stopped rather than terminated, retained volumes, snapshots, public IPv4 addresses, other attached services and purchasing commitments. Review ownership and retention requirements before proposing cleanup. Evaluate rightsizing and remove only explicitly approved unneeded resources with recovery and data policy checks.

**Result to verify**

Verify resource changes, billing trends and service objectives; bill reporting may lag.

**Rollback boundary**

Stop cleanup on uncertain ownership, recovery dependencies or retention obligations.

**Follow-up — Are all costs zero for a stopped EBS-backed instance?**

No; storage and other resources or commitments may still incur costs.

**Prevent recurrence**

Track tags, budgets, inventory and periodic ownership reviews.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec417)

*References:* P0 · Original scenario · [pricing](https://aws.amazon.com/ec2/pricing/) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [terminating instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html) · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [elastic ip addresses eip](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html)

<a name="ec419"></a>
### 35. An EC2 launch fails intermittently with insufficient capacity. What is your approach?

**Situation and task**

A deploy cannot launch required instances of a specific type in one AZ. Verify exact failure and whether existing service capacity is stable.

**Action**

Distinguish capacity from service quota, IAM or template compatibility failures. Explore approved compatible types/AZs or capacity reservation for critical compute, accounting for data locality and application needs. Do not repeatedly create instances without cost guardrails or shift stateful storage blindly.

**Result to verify**

Verify intended instances launch, boot, health and workload capacity before expansion.

**Rollback boundary**

Keep current healthy fleet and revert unsuitable template changes if capacity or compatibility worsens.

**Follow-up — Does a Savings Plan alone reserve AZ capacity?**

No.

**Prevent recurrence**

Use flexible capacity choices where possible and tested AZ recovery planning.

[Commands and interpretation](../cheatsheets/aws-ec2.md#case-ec419)

*References:* P0 · Original scenario · [ec2 capacity reservations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-reservations.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html) · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [describe instance type offerings](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-type-offerings.html)

**Tricky questions**

<a name="ec512"></a>
### 36. Does stopping an EBS-backed EC2 instance stop every AWS charge?

**Interview answer**

No. Stopping usually stops instance compute usage billing, but attached EBS volumes, snapshots, public IPv4 addresses as applicable and other services or commitments may continue to cost money. I compare billing line items and retain necessary recovery/production resources rather than blindly deleting them.

**Follow-up — Can a discount commitment continue despite stopped workloads?**

Yes; check its terms.

*References:* P1 · Documentation-based · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [pricing](https://aws.amazon.com/ec2/pricing/) · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [elastic ip addresses eip](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html)

<a name="ec516"></a>
### 37. Does spot pricing mean EC2 is always interrupted unexpectedly without recovery options?

**Interview answer**

Spot uses spare capacity and may be reclaimed, which makes interruption planning essential. Some interruption actions provide notice but the workflow must tolerate failures regardless. I use durable external state, checkpointing and suitable replacement capacity for flexible workloads. For strict availability requirements I include permitted On-Demand or reserved capacity as appropriate.

**Follow-up — Should a single critical stateful instance rely solely on Spot?**

Not unless the application and recovery design explicitly tolerate the resulting disruption.

*References:* P1 · Documentation-based · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [spot instance termination notices](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html)

## Labs

The runnable offline fixture uses Python 3 only. Run from the repository root:

```bash
python3 tools/check_ec2_fixtures.py
```

 It makes no AWS calls and changes no resources. Do not deploy or restore AWS resources without an authorized account, cost limits, recovery plan and approved operations.

### Lab 1 · Identify the next evidence

For each synthetic triple of system, instance and attached-storage checks, decide which layer you inspect first. Then consider a healthy EC2 status with a failed user transaction. Explain why none of these observations by itself proves the full root cause.

**Expected result**

Six cases cover underlying infrastructure, guest, attached volume, application path, insufficient evidence and healthy service observation. The fixture models a suggested diagnostic priority only; actual simultaneous failures require correlation.



### Lab 2 · Decide whether a recovery path is eligible

Given a hypothetical volume in AZ A, a target in AZ A or B, backup confirmation, old writer fencing and encryption-key access, choose between an approved same-AZ plan, restoring into a new AZ, or stopping because a critical safety condition is missing. Never perform these operations using real cloud resources as part of this fixture.

**Expected result**

Same-AZ plus all gates is eligible for review; different AZ implies restore to the destination AZ. Unverified backup, uncertain writer or missing key access must stop recovery. This is a decision exercise, not a complete AWS permission or storage model.



### Lab 3 · Follow EBS capacity through the guest

Given provider volume size, Linux block device size and mounted filesystem size for a verified target, state which layer needs investigation. Consider a larger volume that the guest doesn't recognize, and a recognized larger device with an unchanged filesystem size. Explain why volume size alone doesn't establish application free space.

**Expected result**

Provider/guest recognition first if underlying capacities disagree; guest partition/LVM/filesystem procedure if block-device size grew but filesystem didn't; verify free blocks/inodes and writes if capacities agree. Stop on unverified identity.



[Home](../README.md) · [Concepts](aws-ec2.md) · [Scenarios and tricky](aws-ec2-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-ec2.md)
