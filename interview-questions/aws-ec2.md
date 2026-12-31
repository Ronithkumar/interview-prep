# AWS EC2, EBS and AMIs · 46 interview questions

<!-- expanded-subject: aws-ec2 -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/aws-ec2.md) · [Scenarios and tricky](aws-ec2-scenarios-and-tricky.md)

Start by verifying account, Region, approved target and authority. Interview answers explain the approach, not a claim of prior production cloud ownership. Use disposable, explicitly authorized labs for real AWS practice; even stopped resources and backups may incur cost.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](aws-ec2-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/aws-ec2.md).
- [1. EC2 fundamentals, machine identity and lifecycle](#topic-1) · 11 questions · [Basic](#ec101) / [Intermediate](#ec202) / [Advanced](#ec307)
- [2. Secure guest access, IAM and metadata](#topic-2) · 5 questions · [Basic](#ec109) / [Intermediate](#ec203)
- [3. Block storage, performance and expansion](#topic-3) · 8 questions · [Basic](#ec107) / [Intermediate](#ec207) / [Advanced](#ec306)
- [4. Images, snapshots, encryption and recovery](#topic-4) · 14 questions · [Basic](#ec111) / [Intermediate](#ec212) / [Advanced](#ec301)
- [5. Health, telemetry and burstable compute](#topic-5) · 3 questions · [Intermediate](#ec201)
- [6. Capacity, purchase models and cost decisions](#topic-6) · 5 questions · [Intermediate](#ec221) / [Advanced](#ec310)

<a name="topic-1"></a>
## 1. EC2 fundamentals, machine identity and lifecycle

**Basic**

<a name="basic"></a>
<a name="ec101"></a>
### 1. How do EC2, EBS and AMIs relate?

**Interview answer**

EC2 provides compute, EBS provides block volumes and an AMI describes what to launch. An EBS-backed AMI can use snapshots for its volume contents. I’d keep runtime data and machine-image recovery plans explicit. In practice I launch an approved AMI with an instance type, network and identity, and keep important data on appropriately backed-up storage rather than assuming the image alone is a backup.

**Follow-up — Can I change the instance size without creating a new AMI?**

Often yes, subject to compatibility and an approved stop/start or replacement procedure.

*References:* P0 · Documentation-based · [Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Instances.html) · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)

<a name="ec102"></a>
### 2. What is an EC2 instance?

**Interview answer**

An EC2 instance is a virtual or supported bare-metal compute environment in an AWS Region and Availability Zone. I choose its operating image, compute and networking configuration, then manage the guest OS, application and access according to the shared responsibility model. AWS manages the underlying infrastructure, but the guest health and deployment are still our responsibility.

**Follow-up — Does EC2 automatically manage application software updates?**

No; the customer owns guest/application maintenance unless another managed capability is configured.

*References:* P0 · Documentation-based · [Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Instances.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html)

<a name="ec103"></a>
### 3. What do you decide before launching an EC2 instance?

**Interview answer**

I verify the account and Region, workload requirements and trusted AMI, compatible instance architecture, approved subnet and security groups, IAM role, access model, storage capacity and encryption. I define bootstrap configuration and monitoring and tag ownership. Before launch I estimate costs and have teardown or replacement criteria. I don't treat console defaults as production-ready.

**Follow-up — What do you use for repeatable launches?**

A versioned launch template or infrastructure-as-code.

*References:* P0 · Documentation-based · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)

<a name="ec104"></a>
### 4. How do instance families differ?

**Interview answer**

Families prioritize different resource mixes: general purpose for balanced applications, compute optimized for compute-heavy work, memory optimized for large in-memory workloads, storage optimized for suitable high local I/O workloads and accelerated compute for specialized devices. I select based on observed CPU, memory, network and storage demands, architecture compatibility and cost—not on name alone.

**Follow-up — Why not always choose the largest type?**

It increases cost and may not address a non-compute bottleneck.

*References:* P0 · Documentation-based · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances.html)

<a name="ec105"></a>
### 5. What is the difference between an instance type and an AMI?

**Interview answer**

The instance type specifies the hardware resource configuration and architecture, while the AMI describes an initial bootable machine image and block device mappings. A compatible type can launch the image with a different resource mix. I verify architecture, boot and virtualization support along with workload and storage requirements because not every AMI can run on every instance type.

**Follow-up — Can an x86 AMI boot unchanged on Arm Graviton?**

Not generally; the AMI and relevant application binaries need compatible architecture.

*References:* P0 · Documentation-based · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html)

<a name="ec106"></a>
### 6. What are the main EC2 lifecycle states?

**Interview answer**

Pending means a launch is underway, running means the instance is active, stopping and stopped indicate transitions or a stopped supported instance, shutting-down and terminated represent final termination. Reboot is a guest restart operation rather than a full stop/start. I examine storage type and expected IP or data changes before selecting a lifecycle action.

**Follow-up — Does running mean the operating system is healthy?**

No; inspect status checks and application health separately.

*References:* P0 · Documentation-based · [ec2 instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [ec2 instance reboot](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-reboot.html) · [terminating instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html)

<a name="ec112"></a>
### 7. What is EC2 user data?

**Interview answer**

User data provides bootstrap instructions or input to supported initialization software on launch, such as cloud-init scripts that install or configure an application. I keep scripts non-secret, idempotent where practical and observable. By default many Linux cloud-init user-data scripts run on first boot only; behavior can differ with configuration and OS. I confirm bootstrap actually succeeded before serving traffic.

**Follow-up — Does updating user data on a stopped instance guarantee it reruns at next start?**

No; execution is controlled by guest initialization software and configuration.

*References:* P0 · Documentation-based · [user data](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html)

**Intermediate**

<a name="ec202"></a>
### 8. How do reboot, stop/start and terminate affect an EC2 instance?

**Interview answer**

A normal reboot restarts the guest and generally keeps instance identity, addresses and instance store data. Stopping an EBS-backed instance keeps eligible EBS volumes but can lose automatically assigned public IPv4 and instance store data; start may use different underlying hardware. Termination is irreversible for that instance and can delete volumes based on settings. I verify data protection first.

**Follow-up — Does stop/start always retain an auto-assigned public IPv4?**

No; use an appropriate stable access or routing design.

*References:* P1 · Documentation-based · [ec2 instance reboot](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-reboot.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [terminating instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html) · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html) · [ec2 instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)

<a name="ec206"></a>
### 9. What should an EC2 launch template capture?

**Interview answer**

I version repeatable launch settings such as approved AMI, compatible instance type, subnet choice or placement expectations, security configuration, role, storage, metadata options and bootstrap input. Consumers should reference a tested version rather than blindly inheriting changes. I verify the resulting instance and application, not just a template creation response.

**Follow-up — Does updating a template automatically rebuild all existing instances?**

No; a separate managed replacement or update process is needed.

*References:* P1 · Documentation-based · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html)

**Advanced**

<a name="ec307"></a>
### 10. How do you plan an EC2 instance-type change?

**Interview answer**

I verify platform and architecture support, attached storage, networking and the new type's feature compatibility. Many type changes require stop/start for EBS-backed instances, which can lose temporary storage and auto-assigned public IPv4. I prefer a tested replacement in a service pool when practical and plan capacity, rollback and downtime. Validate boot, application and metrics afterward.

**Follow-up — Can I switch x86 to Arm simply by resizing?**

Not normally; use a compatible image and application architecture.

*References:* P1 · Documentation-based · [ec2 instance resize](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-resize.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html)

<a name="ec308"></a>
### 11. How do you design a recoverable image pipeline?

**Interview answer**

I start from a trusted base image, automate documented package and hardening changes, test boot and application health, scan and promote immutable image IDs through controlled environments. I exclude secrets and host-specific runtime state, record provenance and retention, and keep a separate data recovery plan. Launch templates reference reviewed versions and rollback points.

**Follow-up — Does a new image automatically replace old instances?**

No; deployment orchestration must promote and replace them.

*References:* P1 · Documentation-based · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html) · [CopyingAMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/CopyingAMIs.html) · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html)

<a name="topic-2"></a>
## 2. Secure guest access, IAM and metadata

**Basic**

<a name="ec109"></a>
### 12. What is an EC2 key pair and how is it used?

**Interview answer**

A key pair supports public-key authentication for supported access flows. For a typical Linux instance the public key is configured for the appropriate OS user, while the private key stays with the authorized user. I protect private key permissions and verify the correct login user, host identity and reachability. The AWS key pair object is not the private key file.

**Follow-up — Can AWS return a private key previously generated and lost?**

No; use an approved recovery method or alternate access.

*References:* P0 · Documentation-based · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html)

<a name="ec110"></a>
### 13. What is the difference between an instance role and an access key file?

**Interview answer**

An IAM role attached through an instance profile supplies temporary credentials to workloads using supported mechanisms. An access key file can embed long-lived credentials and risks accidental disclosure or rotation failures. I use a least-privilege role for an EC2 application that needs AWS APIs and avoid copying credentials into the image or user data.

**Follow-up — Does an IAM role permit every AWS service automatically?**

No; effective authorization depends on policy and other access controls.

*References:* P0 · Documentation-based · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)

**Intermediate**

<a name="ec203"></a>
### 14. How would you securely connect to a private EC2 instance?

**Interview answer**

I prefer approved private management paths, often Systems Manager Session Manager when the instance is managed and its IAM, agent and endpoint/network prerequisites are met. Alternatively an authorized bastion or private connection may provide SSH reachability. I verify the user identity and security group rules and avoid public SSH exposure solely to regain access.

**Follow-up — Does Session Manager need an inbound SSH port?**

Standard Session Manager sessions do not require opening inbound port 22.

*References:* P1 · Documentation-based · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [session manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html)

<a name="ec204"></a>
### 15. How do Session Manager and SSH access differ?

**Interview answer**

SSH connects to a guest daemon over an allowed network path and authenticates an OS account. Session Manager uses AWS identity authorization, managed-node agent connectivity and service endpoints for permitted sessions, without requiring an inbound SSH rule for standard sessions. I check recorded session controls, logging support and access scope; session modes can behave differently.

**Follow-up — Can I connect with Session Manager when agent prerequisites are missing?**

No; first verify managed-node registration, agent, role and endpoint connectivity.

*References:* P1 · Documentation-based · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [session manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html) · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html)

<a name="ec205"></a>
### 16. How does IMDSv2 strengthen instance metadata access?

**Interview answer**

IMDSv2 requires a session-oriented token for metadata requests when tokens are required by instance settings. This is a defense-in-depth improvement over token-optional metadata access and can reduce some request-forgery risks. I configure token requirements, evaluate hop-limit and workload compatibility, use supported SDKs and avoid logging temporary role credentials.

**Follow-up — Does IMDSv2 mean every application is safe from credential theft?**

No; workload isolation, least privilege and application security remain necessary.

*References:* P1 · Documentation-based · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [instancedata data retrieval](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

<a name="topic-3"></a>
## 3. Block storage, performance and expansion

**Basic**

<a name="ec107"></a>
### 17. What is the difference between EBS and instance store?

**Interview answer**

EBS is network-attached block storage that can persist independently of an EC2 instance subject to deletion settings. Instance store is local temporary storage available on supported types; data can survive a reboot but not stop, hibernate, termination or certain hardware failures. I use it only for rebuildable temporary data and keep important data on durable backed-up storage.

**Follow-up — Can you detach an instance store disk and attach it to another instance?**

No.

*References:* P0 · Documentation-based · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [InstanceStorage](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/InstanceStorage.html) · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html)

<a name="ec108"></a>
### 18. What is a root volume versus a data volume?

**Interview answer**

The root device contains the bootable OS and application files required for the machine to start. Additional data volumes can hold workload data, logs or caches separately. Separating them supports independent protection and restores, but I still manage ownership and deletion settings for each block device. Check the actual mount and volume identity before maintenance.

**Follow-up — Does every EBS volume attached to an instance get deleted on termination?**

No; block-device DeleteOnTermination settings determine behavior.

*References:* P0 · Documentation-based · [RootDeviceStorage](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/RootDeviceStorage.html) · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html)

**Intermediate**

<a name="ec207"></a>
### 19. Which EBS volume type would you choose for an ordinary web application?

**Interview answer**

For common boot and application disks I often start by evaluating general-purpose SSD gp3, because performance settings can be chosen independently from size within limits. I evaluate provisioned-IOPS SSD for demanding latency-sensitive workloads and HDD types for suitable sequential-throughput workloads. The final choice uses measured I/O pattern, instance EBS limits and cost.

**Follow-up — Does increasing gp3 size always improve configured IOPS?**

No; gp3 performance can be provisioned separately subject to constraints.

*References:* P1 · Documentation-based · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html) · [general purpose](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html) · [provisioned iops](https://docs.aws.amazon.com/ebs/latest/userguide/provisioned-iops.html)

<a name="ec208"></a>
### 20. What is the relationship between IOPS, throughput and latency?

**Interview answer**

IOPS is the number of I/O operations per second, throughput is data per second and latency is time per operation. Small random requests can be IOPS-bound while large sequential transfers can be throughput-bound. I compare observed read/write sizes, queueing and performance metrics with both volume and instance capabilities before changing storage.

**Follow-up — Does high IOPS alone prove a healthy disk?**

No; monitor latency, queue and application performance too.

*References:* P1 · Documentation-based · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [general purpose](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html) · [provisioned iops](https://docs.aws.amazon.com/ebs/latest/userguide/provisioned-iops.html)

<a name="ec209"></a>
### 21. Why is an EBS volume tied to an Availability Zone?

**Interview answer**

An EBS volume resides in an Availability Zone and generally can be attached to supported EC2 instances in that same AZ. A snapshot is a Region-level backup resource that can be used to create a new volume in another AZ within the Region. Cross-Region recovery requires copying or otherwise making the backup available there.

**Follow-up — Can I attach a volume in one AZ directly to an instance in a different AZ?**

No; create and validate a restored volume in the destination AZ.

*References:* P1 · Documentation-based · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html)

<a name="ec210"></a>
### 22. How would you increase EBS capacity without losing data?

**Interview answer**

I confirm the exact volume, filesystem layout, backups and supported modification. Increasing the EBS size changes the block device capacity; the guest may still need partition or LVM and filesystem expansion. I monitor the modification state, then use the appropriate filesystem-specific procedure and verify block and filesystem sizes. Do not format the existing disk.

**Follow-up — Can EBS Elastic Volumes shrink an existing volume?**

No; shrinking requires a separate planned data migration to a smaller volume.

*References:* P1 · Documentation-based · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html) · [describe volumes modifications](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes-modifications.html)

<a name="ec211"></a>
### 23. How do you identify an EBS volume inside a Nitro-based Linux instance?

**Interview answer**

Device names requested in the EC2 API may appear as NVMe names inside Nitro instances. I use block device inventory, volume-ID mapping and supported identification tools, then compare filesystem UUIDs, mount location and source volume. This prevents formatting or extending the wrong disk when device order changes.

**Follow-up — Should /dev/nvme1n1 be assumed to map to the same volume after reboot?**

No; verify stable identity such as volume ID or filesystem UUID.

*References:* P1 · Documentation-based · [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html) · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

**Advanced**

<a name="ec306"></a>
### 24. How can EC2 instance and volume performance limits interact?

**Interview answer**

A volume may have provisioned IOPS and throughput, but the instance has its own aggregate EBS bandwidth and I/O capabilities. The effective ceiling can be the lower limit or application behavior. I compare per-volume and instance metrics with queueing and latency; adding faster disks won't help when instance bandwidth is already saturated.

**Follow-up — Can two high-performance disks always deliver their combined advertised throughput?**

No; instance capabilities and workload patterns can constrain aggregate results.

*References:* P1 · Documentation-based · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html) · [provisioned iops](https://docs.aws.amazon.com/ebs/latest/userguide/provisioned-iops.html)

<a name="topic-4"></a>
## 4. Images, snapshots, encryption and recovery

**Basic**

<a name="ec111"></a>
### 25. How is an AMI different from an EBS snapshot?

**Interview answer**

An AMI is a launchable machine image definition that can reference EBS snapshots and block device mappings. An EBS snapshot is a point-in-time backup of a volume's block data. To reproduce a machine I use an approved AMI and separately restore any required data; to retrieve a file or disk I can create a volume from a relevant snapshot.

**Follow-up — Can a data volume snapshot alone launch an instance automatically?**

No; launch also requires a suitable bootable image configuration.

*References:* P0 · Documentation-based · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)

**Intermediate**

<a name="ec212"></a>
### 26. How do EBS snapshots work?

**Interview answer**

An EBS snapshot captures block data at a point in time and is generally incremental after the first snapshot of a volume. AWS manages block dependencies, allowing a retained snapshot to restore its full captured volume state. I wait for the appropriate successful backup status and periodically test restore and application recovery. It is not a live shared disk.

**Follow-up — Does creating a snapshot necessarily capture application-level consistency?**

No; application writes and buffers may need coordinated quiescing or another supported backup method.

*References:* P1 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

<a name="ec213"></a>
### 27. How do you recover one file versus a complete failed volume from a snapshot?

**Interview answer**

For a file restore, I create a new volume from the selected snapshot in the authorized recovery instance's AZ and attach it under a verified identity, mounting read-only where appropriate. For a complete replacement I coordinate application stop or fencing, then mount the restored volume and verify data and configuration. Preserve the original rather than destroying it during diagnosis.

**Follow-up — Should the new disk be formatted when restoring a snapshot?**

No; it contains restored block data and an existing filesystem when one was present.

*References:* P1 · Documentation-based · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html)

<a name="ec214"></a>
### 28. Why might a restored EBS volume perform slowly at first?

**Interview answer**

A volume created from a snapshot can experience higher first-access latency for blocks not initialized yet. Depending on workload requirements, AWS provides approaches such as initializing the volume through supported reads or fast snapshot restore where configured. I check exact feature availability, cost and workload requirements, then warm and validate the recovered volume under approved conditions.

**Follow-up — Will every volume restored from a snapshot instantly have its full steady-state performance?**

Not necessarily; initialization behavior depends on the selected method.

*References:* P1 · Documentation-based · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs fast snapshot restore](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-fast-snapshot-restore.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html)

<a name="ec215"></a>
### 29. How does EBS encryption depend on AWS KMS?

**Interview answer**

EBS encryption uses AWS KMS keys to protect volume data and related encrypted snapshots, generally transparently to the application. Launch, copy and attach operations may require access to the correct key and service-created grants. I verify key state, Region and effective permissions rather than broadly granting KMS actions or storing raw key material.

**Follow-up — Can loss of key access block recovery from an encrypted snapshot?**

Yes; keep key availability and permissions in the disaster recovery plan.

*References:* P1 · Documentation-based · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)

<a name="ec216"></a>
### 30. How can you encrypt an existing unencrypted EBS volume?

**Interview answer**

I do not assume the current volume can be toggled in place. I create a consistent snapshot, make an encrypted copy or use the supported encrypted restore process, then create the encrypted replacement volume in the right AZ. The application migration requires a safe cutover, verification and rollback retention. Coordinate KMS access and backup policy.

**Follow-up — Can you convert an encrypted EBS volume to unencrypted by changing a flag?**

No; use approved supported recovery or data migration, with policy restrictions.

*References:* P1 · Documentation-based · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs copy snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

<a name="ec217"></a>
### 31. What changes when copying an AMI to another Region?

**Interview answer**

AMIs are Region-specific; copying creates a distinct AMI in the destination Region and associated snapshots. I verify image completion, destination KMS configuration, architecture and intended consumers. Network, IAM, launch templates, secrets and service routing are separately defined there. Copying requires time and can incur storage or transfer charges.

**Follow-up — Does the copied AMI keep the same ID?**

No; it obtains a destination-region AMI ID.

*References:* P1 · Documentation-based · [CopyingAMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/CopyingAMIs.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [ebs copy snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html)

<a name="ec220"></a>
### 32. How can you automate snapshot retention without relying on manual backups?

**Interview answer**

I use a supported lifecycle or backup policy with deliberate tags, schedules, retention and protected copies as required. I monitor policy failures and periodically restore an application into a safe environment. The goal is not simply creating snapshots, but meeting recovery objectives and preserving access to needed encryption keys. I avoid arbitrary cleanup based only on snapshot age.

**Follow-up — Does a policy guarantee all related data is backed up?**

No; verify coverage, tag selection, application consistency and restore tests.

*References:* P1 · Documentation-based · [snapshot lifecycle](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-lifecycle.html) · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)

**Advanced**

<a name="advanced"></a>
<a name="ec301"></a>
### 33. How would you make a consistent recovery point?

**Interview answer**

I’d coordinate application writes and related volumes, choose a supported backup method and validate a separate restore. A crash-consistent snapshot may still require database recovery. For a multi-volume application, I record a compatible recovery set and ask the application owner about quiescing, transactional consistency and retention. I verify a representative transaction after restoration, not merely snapshot completion.

**Follow-up — What information identifies the recovery point?**

Snapshot or backup IDs, timestamps, related volume set, application version and required keys.

*References:* P1 · Documentation-based · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html) · [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)

<a name="ec302"></a>
### 34. How would you design an EC2 recovery plan for loss of one AZ?

**Interview answer**

I use a reproducible machine image and launch configuration, a protected application-data backup or replication strategy, and compatible capacity in another AZ. I record required IAM, networking and routing as infrastructure configuration. Restore volumes from the right recovery point in the new AZ, fence any previous writer and verify health and data before shifting traffic.

**Follow-up — Does EBS automatically replicate volume attachment across AZs?**

No; use supported backup/restore or application-level multi-AZ architecture.

*References:* P1 · Documentation-based · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [CopyingAMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/CopyingAMIs.html)

<a name="ec303"></a>
### 35. How would you replace a production instance instead of repairing it in place?

**Interview answer**

I determine whether the fault affects a stateless host or durable data. A replacement from a tested image and launch template can reduce risky in-place edits, provided required data and configuration are compatible. I prepare it in isolation, verify status and representative transactions, then shift traffic in a controlled way while retaining the previous recoverable state.

**Follow-up — When is replacing blindly dangerous?**

When the old host may hold unreplicated state or another writer remains active.

*References:* P1 · Documentation-based · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html) · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

<a name="ec304"></a>
### 36. How do you safely troubleshoot a cross-account shared AMI launch?

**Interview answer**

I distinguish launching a shared image from copying it or restoring the underlying snapshots directly. For normal shared-AMI launch, AWS grants launch access to referenced snapshots; separately sharing them is not ordinarily required. Encrypted images require compatible customer-managed KMS key access and default AWS-managed keys cannot be shared this way. I verify launch permission, Region, key and exact error first.

**Follow-up — Does sharing the AMI permit the receiver to use its KMS key automatically?**

No; key permissions must be granted appropriately.

*References:* P1 · Original on a reported topic · [sharingamis explicit](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sharingamis-explicit.html) · [CopyingAMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/CopyingAMIs.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [ebs modifying snapshot permissions](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modifying-snapshot-permissions.html) · [E66](../research/INTERVIEW-EXPERIENCES.md#e66)

<a name="ec305"></a>
### 37. How would you perform a safe storage migration when data cannot be lost?

**Interview answer**

I establish backup, target volume and application cutover requirements, identify writers and plan a supported copy or snapshot/restore. For a live transactional application I require controlled quiescing or validated replication and verify data consistency on the target without creating simultaneous writers. The old volume remains protected until recovery and rollback decisions are complete.

**Follow-up — Can copying a filesystem under active writes guarantee consistent database files?**

No; coordinate application-supported consistency.

*References:* P1 · Documentation-based · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html)

<a name="ec309"></a>
### 38. How would you ensure reliable backups of encrypted EC2 data across accounts or Regions?

**Interview answer**

I choose protected destinations and supported snapshot/backup copy workflows. Validate Region-specific key availability, destination access and separation between workload and backup permissions. I record source and destination backup evidence and run authorized restore drills with the recovery identity. Retention and deletion controls should protect both data and keys.

**Follow-up — Can an unreadable old key make retained encrypted backup data useless for recovery?**

Yes; key access is an essential recovery dependency.

*References:* P1 · Documentation-based · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [ebs copy snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html) · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)

<a name="topic-5"></a>
## 5. Health, telemetry and burstable compute

**Intermediate**

<a name="intermediate"></a>
<a name="ec201"></a>
### 39. Which health check failed?

**Interview answer**

A system check points toward underlying AWS infrastructure, an instance check toward guest reachability. Supported instances can also expose attached EBS checks. I’d use the exact status before acting. A healthy infrastructure and guest check still do not measure SSH authentication or an application's business transactions. I would correlate alarms, console boot evidence and service logs before deciding recovery.

**Follow-up — Can status checks pass while the website is broken?**

Yes; applications need their own health and end-to-end checks.

*References:* P1 · Original on a reported topic · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [describe instance status](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-status.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec218"></a>
### 40. How do you distinguish EC2 CPU usage and memory metrics?

**Interview answer**

EC2 publishes standard instance metrics such as CPU utilization and network activity. Guest OS memory utilization and filesystem usage generally need an agent or another monitoring integration. During incidents I compare CloudWatch trends with guest-level process and memory data if access is safe. Missing guest metrics are not evidence that memory is healthy.

**Follow-up — Does EC2 detailed monitoring automatically provide guest filesystem usage?**

No; that requires guest metrics or another appropriate collector.

*References:* P1 · Original on a reported topic · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [E64](../research/INTERVIEW-EXPERIENCES.md#e64)

<a name="ec219"></a>
### 41. What are CPU credits on burstable instance types?

**Interview answer**

Burstable types have baseline CPU performance and accumulate credits for below-baseline work; they use credits when bursting above baseline. Standard mode may constrain sustained bursts when credits run out; Unlimited mode may permit continued bursting with surplus charges depending on usage and type. I inspect credit balance and latency before concluding compute size is the problem.

**Follow-up — Would a larger burstable instance always fix sustained CPU demand economically?**

Not necessarily; compare sustained workload behavior with non-burstable types and cost.

*References:* P1 · Documentation-based · [burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [pricing](https://aws.amazon.com/ec2/pricing/)

<a name="topic-6"></a>
## 6. Capacity, purchase models and cost decisions

**Intermediate**

<a name="ec221"></a>
### 42. How do Savings Plans, Reserved Instances and Spot differ from On-Demand?

**Interview answer**

On-Demand avoids long-term commitment. Savings Plans provide discounts for eligible usage based on a spending commitment; Reserved Instances provide billing benefits according to terms, with some zonal reservations also covering capacity. Spot uses spare capacity and can be interrupted. I match commitments to predictable usage and use Spot for workloads designed for interruption.

**Follow-up — Does every discount commitment guarantee capacity?**

No; billing discount and capacity assurance are separate concerns.

*References:* P1 · Documentation-based · [pricing](https://aws.amazon.com/ec2/pricing/) · [what is savings plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html) · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)

<a name="ec222"></a>
### 43. What is an EC2 Capacity Reservation?

**Interview answer**

An On-Demand Capacity Reservation reserves matching compute capacity in a specified AZ, useful for important workloads with strict start or recovery requirements. I align type, zone and platform with the reservation matching rules and understand that unused capacity can be billed. It is separate from general discount commitments; evaluate both coverage and cost.

**Follow-up — Should a Capacity Reservation be used just to reduce prices?**

No; its defining purpose is capacity assurance.

*References:* P1 · Documentation-based · [ec2 capacity reservations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-reservations.html) · [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html) · [what is savings plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)

<a name="ec223"></a>
### 44. How do Spot interruptions influence workload design?

**Interview answer**

Spot capacity can be reclaimed, so I choose workloads that tolerate interruption, use checkpoints, durable external data and multiple compatible capacity pools. EC2 may provide an interruption notice before stop or termination, but workflows must be safe even when immediate disruption occurs. I monitor replacement capacity and avoid relying solely on a single Spot instance for critical state.

**Follow-up — Can you promise exactly two minutes of warning for every interruption behavior?**

No; notice behavior and interruption type differ, so design for interruption regardless.

*References:* P1 · Documentation-based · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [spot instance termination notices](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html)

<a name="ec224"></a>
### 45. How would you choose a right-sized EC2 instance?

**Interview answer**

I review CPU, memory via guest metrics, network throughput, EBS throughput and latency, peak versus baseline behavior, and application objectives. Compute Optimizer recommendations provide a starting point, not an unconditional instruction. I test a compatible change on representative workloads, compare costs and performance and keep a rollback option.

**Follow-up — Is daily average CPU enough to downsize?**

No; peaks, memory, I/O and reliability capacity can be hidden by an average.

*References:* P1 · Documentation-based · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html)

**Advanced**

<a name="ec310"></a>
### 46. How would you reduce EC2 cost while avoiding reliability regression?

**Interview answer**

I start from measured utilization, latency requirements, availability targets and current billing. Right-size via canaries, stop genuinely disposable idle capacity, remove approved unattached resources only after ownership verification and select commitments for steady usage. Use Spot for interruptible workloads and monitor downstream cost shifts. Keep rollback and verify service objectives after each change.

**Follow-up — Does terminating an instance guarantee all associated cost stops?**

No; retained volumes, snapshots, IPs, other services and commitments may still cost money.

*References:* P1 · Documentation-based · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html) · [pricing](https://aws.amazon.com/ec2/pricing/) · [what is savings plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [ec2 capacity reservations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-reservations.html)

## Quick revision

- [How do EC2, EBS and AMIs relate?](#ec101) · [How do reboot, stop/start and terminate affect an EC2 instance?](#ec202) · [How do you plan an EC2 instance-type change?](#ec307)
- [What is an EC2 key pair and how is it used?](#ec109) · [How would you securely connect to a private EC2 instance?](#ec203)
- [What is the difference between EBS and instance store?](#ec107) · [Which EBS volume type would you choose for an ordinary web application?](#ec207) · [How can EC2 instance and volume performance limits interact?](#ec306)
- [How is an AMI different from an EBS snapshot?](#ec111) · [How do EBS snapshots work?](#ec212) · [How would you make a consistent recovery point?](#ec301)
- [Which health check failed?](#ec201)
- [How do Savings Plans, Reserved Instances and Spot differ from On-Demand?](#ec221) · [How would you reduce EC2 cost while avoiding reliability regression?](#ec310)

## References

Official technical references reviewed in this chapter.

- [Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Instances.html)
- [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html)
- [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html)
- [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html)
- [creating an ami ebs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html)
- [CopyingAMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/CopyingAMIs.html)
- [sharingamis explicit](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sharingamis-explicit.html)
- [RootDeviceStorage](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/RootDeviceStorage.html)
- [ec2 instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
- [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html)
- [ec2 instance reboot](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-reboot.html)
- [terminating instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html)
- [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html)
- [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html)
- [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html)
- [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html)
- [ec2 serial console](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-serial-console.html)
- [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)
- [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
- [instancedata data retrieval](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html)
- [user data](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html)
- [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html)
- [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)
- [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html)
- [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html)
- [burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances.html)
- [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html)
- [InstanceStorage](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/InstanceStorage.html)
- [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html)
- [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html)
- [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)
- [general purpose](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html)
- [provisioned iops](https://docs.aws.amazon.com/ebs/latest/userguide/provisioned-iops.html)
- [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html)
- [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html)
- [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)
- [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)
- [ebs creating snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-snapshot.html)
- [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)
- [ebs copy snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html)
- [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html)
- [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html)
- [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)
- [ebs modifying snapshot permissions](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modifying-snapshot-permissions.html)
- [ebs fast snapshot restore](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-fast-snapshot-restore.html)
- [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html)
- [monitoring volume status](https://docs.aws.amazon.com/ebs/latest/userguide/monitoring-volume-status.html)
- [ebs volumes multi](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes-multi.html)
- [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)
- [snapshot lifecycle](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-lifecycle.html)
- [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)
- [session manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html)
- [troubleshooting managed nodes](https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-managed-nodes.html)
- [pricing](https://aws.amazon.com/ec2/pricing/)
- [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html)
- [spot instance termination notices](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html)
- [what is savings plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html)
- [ec2 reserved instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html)
- [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html)
- [ec2 capacity reservations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-reservations.html)
- [ec2 instance resize](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-resize.html)
- [describe instance status](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-status.html)
- [describe instances](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instances.html)
- [get console output](https://docs.aws.amazon.com/cli/latest/reference/ec2/get-console-output.html)
- [describe volumes](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html)
- [describe volume status](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volume-status.html)
- [describe images](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-images.html)
- [describe snapshots](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-snapshots.html)
- [describe image attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-image-attribute.html)
- [describe volumes modifications](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes-modifications.html)
- [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [describe instance information](https://docs.aws.amazon.com/cli/latest/reference/ssm/describe-instance-information.html)
- [VPC_SecurityGroups](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_SecurityGroups.html)
- [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html)
- [whatisbackup](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)
- [elastic ip addresses eip](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html)
- [get metric statistics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-statistics.html)
- [list metrics](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/list-metrics.html)
- [describe instance type offerings](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-type-offerings.html)

[Home](../README.md) · [Concepts](aws-ec2.md) · [Scenarios and tricky](aws-ec2-scenarios-and-tricky.md) · [Debug](../cheatsheets/aws-ec2.md)
