# AWS EC2, EBS and AMIs · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/aws-ec2.md) · [Scenarios](../interview-questions/aws-ec2-scenarios-and-tricky.md) · [Safety guide](README.md)

**P** AWS CLI examples are audited API reads: first verify your approved account, profile and Region using the scoped diagnostic role (STS caller identity against intended account). Every resource variable must be set to the verified target. The guest commands and bounded SSH probe are authorized diagnostics only; do not expose credentials, logs, resource IDs or customer data. Never retrieve metadata credentials, Secret values, user data or key material for display. **C** Recovery changes require approved scope, capacity, cost and rollback plan. **X** Never force-detach, overwrite/format/delete data or create competing writers when ownership or backup is uncertain. Use AWS provider docs and [general AWS safety guide](aws.md) for account/target checks and cross-module network troubleshooting.

## Find the symptom

- [An instance is unreachable after a kernel update. What next?](#case-ec401)
- [EC2 system status check fails. What would you do?](#case-ec402)
- [EC2 has a public IP and an allowed security group rule but SSH times out. What next?](#case-ec403)
- [SSH reaches the server but returns Permission denied (publickey). How do you isolate it?](#case-ec404)
- [Session Manager doesn't list the private EC2 instance. What do you check?](#case-ec405)
- [EC2 is Running and status checks pass but the API returns errors. How do you troubleshoot?](#case-ec406)
- [CPU is sustained at 100% and latency increases on an EC2 host. How do you diagnose it?](#case-ec407)
- [A guest volume is full and the application cannot write logs. What is the safe fix?](#case-ec408)
- [EBS size was increased but the operating system still shows the old disk capacity. How do you resolve it?](#case-ec409)
- [An EBS volume cannot attach to a replacement instance. Why?](#case-ec410)
- [A restored disk is attached but appears empty or is mounted at the wrong path. What next?](#case-ec411)
- [A workload is slow after restoring from an EBS snapshot. How do you investigate?](#case-ec412)
- [A shared encrypted AMI is visible but the target AWS account cannot launch it. What do you check?](#case-ec413)
- [An encrypted volume restore fails after a KMS policy change. How do you proceed?](#case-ec414)
- [A burstable EC2 instance becomes slow during sustained demand. How do you isolate credit exhaustion?](#case-ec415)
- [An approved AMI launch works but bootstrap configuration is missing. How do you troubleshoot?](#case-ec416)
- [The monthly EC2 bill rises after shutting down several servers. How would you investigate?](#case-ec417)
- [A new EC2 instance cannot read from S3 although the expected role is attached. How do you diagnose from the host?](#case-ec418)
- [An EC2 launch fails intermittently with insufficient capacity. What is your approach?](#case-ec419)

## Case EC401

[EC401 · An instance is unreachable after a kernel update. What next?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec401)

**Scope** — A maintenance window ended with unreachable application/SSH. Confirm instance identity, affected scope, recent kernel changes and protected recovery point.

**P · Evidence commands**

```bash
aws ec2 describe-instance-status --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --include-all-instances --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 get-console-output --instance-id "${APPROVED_INSTANCE_ID:?set approved instance id}" --latest --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Status and boot logs showing guest failure support OS-recovery path; avoid changing networking by guess. The --latest option is supported for Nitro-based instances; use ordinary retained console output if unavailable.

**Mitigate · C** — I’d compare status checks, console output and boot evidence. For a guest boot regression I’d launch a known-good replacement and recover data from a protected copy. Determine whether the old host can still write before switching stateful workloads; use authorized recovery procedure.

**Rollback** — Keep old volume and instance isolated until replacement passes checks. Switch traffic back only to a healthy compatible target.

**Verify** — Verify mounts, application reads and a controlled transaction. Compare status checks and user-facing recovery.

**Prevent** — Rehearse restore before future patch waves and canary kernel upgrades.

[monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [get console output](https://docs.aws.amazon.com/cli/latest/reference/ec2/get-console-output.html)

## Case EC402

[EC402 · EC2 system status check fails. What would you do?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec402)

**Scope** — An instance has a failed system check and affected traffic. Identify if other replicas can safely serve and whether data is protected.

**P · Evidence commands**

```bash
aws ec2 describe-instance-status --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --include-all-instances --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — SystemStatus failure narrows host/infrastructure hypotheses rather than proving guest misconfiguration.

**Mitigate · C** — Inspect exact failed checks, AWS Health events and affected workload. Underlying host fault may resolve through AWS recovery; for eligible workloads an approved recovery or replacement path may be appropriate. Preserve temporary data if accessible before considering stop/start, and never blindly terminate stateful host.

**Rollback** — Abort disruptive operation if backups, capacity or writer ownership are uncertain.

**Verify** — Verify system and instance checks, replacement health and original user transaction.

**Prevent** — Use alerts on exact status check dimensions and tested protected replacements.

[monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html) · [ec2 instance lifecycle](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [instance store lifetime](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html)

## Case EC403

[EC403 · EC2 has a public IP and an allowed security group rule but SSH times out. What next?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec403)

**Scope** — A known approved SSH path times out. Confirm actual source, intended instance and current address rather than opening access broadly.

**P · Evidence commands**

```bash
aws ec2 describe-instance-status --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --include-all-instances --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Status healthy with timeout shifts focus to path/listener; timeout alone doesn't pinpoint one layer.

**Mitigate · C** — Inspect system/instance status, correct public/private path, route and gateway design, source-specific security group, network ACL return path and guest firewall/listener if alternate access exists. Compare healthy instance in same expected topology. Change only the proven narrow rule or configuration.

**Rollback** — Revert unauthorized exposure or restore previous rule if other controls become weaker.

**Verify** — Test approved source connection and ensure unauthorized source remains disallowed.

**Prevent** — Keep documented management path and negative access checks.

[TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [VPC_SecurityGroups](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_SecurityGroups.html) · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)

## Case EC404

[EC404 · SSH reaches the server but returns Permission denied (publickey). How do you isolate it?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec404)

**Scope** — Network path responds but OS authentication fails. Record correct instance identity, AMI login user and intended key without exposing private material.

**P · Evidence commands**

```bash
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --query 'Reservations[].Instances[].{Image:ImageId,KeyName:KeyName,State:State.Name}' --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
ssh -v -o ConnectTimeout=5 -i "${APPROVED_KEY_PATH:?set approved key path}" "${APPROVED_USER:?set approved user}@${APPROVED_HOST:?set approved host}"
```

**Interpret** — Read verbose commands only in an authorized probe; Permission denied indicates authentication failure rather than timeout.

**Mitigate · C** — Check login user, local key permissions and approved public-key identity; use an existing authorized Session Manager session or other recovery access to inspect guest account, authorized_keys ownership and SSH authentication logs. Restore only approved access, retaining host-key validation and audit trail.

**Rollback** — Remove unauthorized key entries or revert an unsafe SSH config if attempted correction fails.

**Verify** — Verify intended user's login and existing access controls without disclosing key material.

**Prevent** — Prefer scoped managed sessions and documented key recovery.

[TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [ec2 key pairs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html) · [connect to linux instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

## Case EC405

[EC405 · Session Manager doesn't list the private EC2 instance. What do you check?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec405)

**Scope** — A private instance should be managed, but the console does not list it as online. Identify account, Region, expected role and known agent health.

**P · Evidence commands**

```bash
aws ssm describe-instance-information --filters "Key=InstanceIds,Values=${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Missing managed record indicates registration/connectivity/permissions issue; inspect exact prerequisites.

**Mitigate · C** — Check managed-node inventory, SSM Agent installation/version/service, required role policy and network endpoint/DNS connectivity for the current Region and agent requirements. Review authorized console evidence or existing access; correct the smallest missing prerequisite instead of opening public SSH by default.

**Rollback** — Revert an overbroad role grant or unnecessary network exposure, and retain previous recovery path.

**Verify** — Verify managed-node online status and an authorized session with correct identity and logging configuration.

**Prevent** — Bake agent configuration, verify roles and endpoint connectivity during instance bootstrap.

[session manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html) · [troubleshooting managed nodes](https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-managed-nodes.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [describe instance information](https://docs.aws.amazon.com/cli/latest/reference/ssm/describe-instance-information.html) · [iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html)

## Case EC406

[EC406 · EC2 is Running and status checks pass but the API returns errors. How do you troubleshoot?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec406)

**Scope** — Basic infrastructure checks are healthy, yet users report application errors. Determine affected operation, traffic path and deploy version.

**P · Evidence commands**

```bash
aws ec2 describe-instance-status --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --include-all-instances --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
systemctl status api.service --no-pager;
journalctl -u api.service --since '10 minutes ago' --no-pager
```

**Interpret** — AWS checks only bound infrastructure/guest reachability; guest service logs and transaction checks address app failure.

**Mitigate · C** — Check application health and logs, listener, guest resource metrics and downstream dependencies via an approved management path. Compare user-facing request with authorized local read and historical telemetry. Correct the first confirmed application/config regression or restore a known-good compatible release.

**Rollback** — Restore previous release or configuration if error rate or data compatibility worsens.

**Verify** — Verify a representative client transaction and latency/error trend, not only EC2 status.

**Prevent** — Add end-to-end health checks and application telemetry independent of infrastructure status.

[monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [Install CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html) · [TroubleshootingInstancesConnecting](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/TroubleshootingInstancesConnecting.html) · [troubleshoot unreachable instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/troubleshoot-unreachable-instance.html)

## Case EC407

[EC407 · CPU is sustained at 100% and latency increases on an EC2 host. How do you diagnose it?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec407)

**Scope** — A service degrades during high CPU utilization. Identify workload changes and instance type, compare other replicas and establish CPU history.

**P · Evidence commands**

```bash
top -b -n 2 -d 1;
ps -eo pid,ppid,comm,%cpu,%mem --sort=-%cpu;
aws cloudwatch list-metrics --namespace AWS/EC2 --metric-name CPUUtilization --dimensions "Name=InstanceId,Value=${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Top samples identify candidate processes; standard metric baseline and credits require exact timestamp/instance correlation.

**Mitigate · C** — Use CloudWatch CPU data for exact instance/time and approved guest process/thread sampling. For burstable instances compare CPU credits and mode. Correlate with deploy, traffic and dependency behavior. Tune or revert confirmed workload regression; evaluate compatible capacity change only after measuring.

**Rollback** — Undo a harmful configuration or sizing change if latency, cost or error thresholds fail.

**Verify** — Verify process CPU, credit behavior if applicable and service performance under representative demand.

**Prevent** — Alert on sustained utilization and credits, load-test before sizing commitments.

[viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html)

## Case EC408

[EC408 · A guest volume is full and the application cannot write logs. What is the safe fix?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec408)

**Scope** — Write failures affect the application. Determine exact filesystem and whether blocks or inodes are exhausted; avoid deleting evidence.

**P · Evidence commands**

```bash
df -hT;
df -i;
lsblk -f;
aws ec2 describe-volumes --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Filesystem size may not match underlying EBS size; inodes or open unlinked files can cause separate issues.

**Mitigate · C** — Inspect df -hT, df -i and filesystem/volume identity, then use scoped usage checks considering I/O load. Determine whether logs, open-deleted files or other data caused pressure. Use approved retention or growth plan; if resizing EBS, modify the verified volume then expand the matching guest filesystem according to its type.

**Rollback** — Stop if volume or filesystem identity is uncertain; use backup/approved recovery rather than blind destructive actions.

**Verify** — Verify filesystem blocks/inodes, new writes, original application function and monitoring.

**Prevent** — Set disk/inode alarms, log retention and volume growth procedure.

[recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html) · [ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [describe volumes](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html)

## Case EC409

[EC409 · EBS size was increased but the operating system still shows the old disk capacity. How do you resolve it?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec409)

**Scope** — A planned volume expansion finished or is underway, but the mounted filesystem has not grown. Confirm exact target and backup before mutation.

**P · Evidence commands**

```bash
aws ec2 describe-volumes-modifications --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
lsblk -f;
df -hT
```

**Interpret** — Provider modification status plus block and filesystem size differences identify which step remains.

**Mitigate · C** — Inspect modification state, block device identity and partition/LVM/filesystem sizes. Use the supported guest expansion procedure only for the verified filesystem and layout; the operation may differ for XFS, ext4 and LVM. Never create a new filesystem over the existing data.

**Rollback** — Pause if names or layout disagree, use snapshot-backed supervised recovery if needed.

**Verify** — Verify expanded block size and filesystem capacity plus safe app writes.

**Prevent** — Document separate provider and guest expansion steps and verify each.

[ebs modify volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html) · [describe volumes modifications](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes-modifications.html) · [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)

## Case EC410

[EC410 · An EBS volume cannot attach to a replacement instance. Why?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec410)

**Scope** — A recovery volume is present but attach fails. Identify volume state, AZ, target identity and any existing owner.

**P · Evidence commands**

```bash
aws ec2 describe-volumes --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — AZ mismatch or in-use attachment explains common failures; verify recovery safety before acting.

**Mitigate · C** — Check whether instance and volume share the same AZ, volume attachment/state, applicable type and attachment constraints and exact API error. If the old instance may still write, coordinate fencing before reattaching; use a new restored volume in target AZ if needed. Avoid force-detach guesses.

**Rollback** — Do not attach a second writer or destroy prior data when ownership is uncertain.

**Verify** — Confirm intended attachment, stable device identity, approved mount and application recovery.

**Prevent** — Record AZ and attachment constraints in provisioning templates and recovery drills.

[ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [ebs volumes multi](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes-multi.html) · [describe volumes](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-volumes.html)

## Case EC411

[EC411 · A restored disk is attached but appears empty or is mounted at the wrong path. What next?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec411)

**Scope** — After recovery, app sees unexpected data. Preserve both old and restored volumes; determine the exact path it reads.

**P · Evidence commands**

```bash
lsblk -f;
findmnt --target "${APPROVED_MOUNT:?set approved mount}";
aws ec2 describe-volumes --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Different filesystem UUID or unexpected mount source indicates mapping or wrong snapshot, not necessarily destroyed data.

**Mitigate · C** — Compare volume ID, NVMe mapping, filesystem UUID, partition layout and intended mount path. Check snapshot identity and recovery timestamp. Inspect read-only where appropriate; if fstab or mount mapping is wrong, correct the verified mapping in approved maintenance. Do not format an apparently blank device before identity verification.

**Rollback** — Restore prior approved mapping or isolate restored copy if data content is inconsistent.

**Verify** — Verify expected filesystem identity, existing files/database recovery and application transaction.

**Prevent** — Use stable filesystem identifiers, volume tags and restore checks.

[ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs attaching volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html) · [identify nvme ebs device](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html) · [recognize expanded volume linux](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

## Case EC412

[EC412 · A workload is slow after restoring from an EBS snapshot. How do you investigate?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec412)

**Scope** — The new service passes status checks but cold-read latency is elevated after restore. Identify workload I/O and expected performance.

**P · Evidence commands**

```bash
aws ec2 describe-volumes --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-volume-status --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
iostat -xz 1 3
```

**Interpret** — Volume health alone does not measure runtime latency; compare cold/warm reads and instance limits.

**Mitigate · C** — Compare EBS latency/queue and throughput metrics, volume type/provisioned performance, instance EBS capacity and application caches. Snapshot block initialization may contribute to cold-read latency. Consider approved initialization or fast snapshot restore approach if suitable, and compare observed improvement.

**Rollback** — Revert traffic to verified healthy compatible capacity if recovery objectives cannot be met.

**Verify** — Verify workload latency at representative demand and volume performance over time.

**Prevent** — Plan initialization and restore-time objectives; test recovery load, not only attach success.

[ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html) · [ebs fast snapshot restore](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-fast-snapshot-restore.html) · [using_cloudwatch_ebs](https://docs.aws.amazon.com/ebs/latest/userguide/using_cloudwatch_ebs.html) · [ebs volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)

## Case EC413

[EC413 · A shared encrypted AMI is visible but the target AWS account cannot launch it. What do you check?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec413)

**Scope** — Cross-account deployment fails. Confirm intended account/Region, exact AMI and error, including asynchronous launch failures.

**P · Evidence commands**

```bash
aws ec2 describe-images --image-ids "${APPROVED_AMI_ID:?set approved ami id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-image-attribute --image-id "${APPROVED_AMI_ID:?set approved ami id}" --attribute launchPermission --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Visible AMI and failed launch points to compatibility, permissions or key usage; inspect exact failure rather than assuming snapshot sharing. Verify launchPermission from a principal with permission to inspect the attribute (normally the owner side).

**Mitigate · C** — Verify AMI launch permission, compatible type and Region, KMS key identity/state and approved permissions for any encrypted backing snapshots. Normal shared AMI launch does not require separately sharing its snapshots; copy or direct restore is a different operation. Work with the key owner for narrowly scoped access, never public image sharing.

**Rollback** — Revert unintended permissions and retain tested prior approved image.

**Verify** — Launch only in approved sandbox using intended principal, verify boot and application without expanding unrelated access.

**Prevent** — Test shared AMI launch with target identity and document encryption/key requirements.

[sharingamis explicit](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sharingamis-explicit.html) · [ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [describe image attribute](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-image-attribute.html)

## Case EC414

[EC414 · An encrypted volume restore fails after a KMS policy change. How do you proceed?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec414)

**Scope** — Disaster recovery cannot create or attach an encrypted volume. Verify backup state, key ID and caller identity.

**P · Evidence commands**

```bash
aws ec2 describe-snapshots --snapshot-ids "${APPROVED_SNAPSHOT_ID:?set approved snapshot id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-volumes --volume-ids "${APPROVED_VOLUME_ID:?set approved volume id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Encrypted and KmsKeyId fields identify dependency; key state/authorization and exact error are required to establish cause.

**Mitigate · C** — Inspect exact volume/snapshot and KMS failure records with authorized key owner, check Region, key state and required permissions/grants. Restore narrowly scoped approved access or use a protected compatible recovery copy if available. Never disable encryption or generate broad wildcards to bypass policy.

**Rollback** — Undo unintended permission expansion and stop if recovery key ownership remains uncertain.

**Verify** — Validate actual restored encrypted volume and application recovery with intended principal.

**Prevent** — Test backups with recovery roles and protect critical key availability.

[ebs encryption requirements](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption-requirements.html) · [key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html) · [ebs encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html) · [ebs restoring volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html)

## Case EC415

[EC415 · A burstable EC2 instance becomes slow during sustained demand. How do you isolate credit exhaustion?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec415)

**Scope** — Latency rises after long periods of load on a known burstable instance. Confirm credit mode and workload timeline.

**P · Evidence commands**

```bash
aws cloudwatch list-metrics --namespace AWS/EC2 --metric-name CPUCreditBalance --dimensions "Name=InstanceId,Value=${APPROVED_INSTANCE_ID:?set approved instance id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
top -b -n 2 -d 1
```

**Interpret** — Use time-aligned metric data, not list-metrics alone, to confirm depletion; guest samples distinguish active work.

**Mitigate · C** — Compare CPUUtilization, CPUCreditBalance and applicable surplus credit metrics with guest process load. Distinguish Standard-mode constraints from Unlimited-mode cost risk and application dependency bottleneck. Test a suitable non-burstable type or workload change under approved process rather than switching blindly.

**Rollback** — Restore former verified capacity if performance or cost exceeds thresholds.

**Verify** — Repeat representative load and compare CPU, latency, credit/cost behavior.

**Prevent** — Size sustained CPU work from measurements and alert on credit/cost trends.

[burstable performance instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-performance-instances.html) · [burstable credits baseline concepts](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) · [viewing_metrics_with_cloudwatch](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · [pricing](https://aws.amazon.com/ec2/pricing/) · [view ec2 recommendations](https://docs.aws.amazon.com/compute-optimizer/latest/ug/view-ec2-recommendations.html)

## Case EC416

[EC416 · An approved AMI launch works but bootstrap configuration is missing. How do you troubleshoot?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec416)

**Scope** — A new instance starts and status checks pass but required application files/configuration are absent.

**P · Evidence commands**

```bash
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --query 'Reservations[].Instances[].{Image:ImageId,Template:LaunchTemplate}' --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
cloud-init status --long
```

**Interpret** — Template/image mismatch or cloud-init error narrows the problem; logs may contain sensitive output.

**Mitigate · C** — Confirm intended template version and user-data expectations, inspect appropriate cloud-init or bootstrap logs and command exit evidence. Compare network dependencies, package sources, permissions and image state. Rebuild a tested image or fix bootstrap safely; do not paste secrets into user data or rerun side-effectful scripts blindly.

**Rollback** — Restore prior tested template or keep new host out of traffic if validation fails.

**Verify** — Verify actual config, version, service state and representative transaction.

**Prevent** — Make bootstrap observable and idempotent; pin dependencies and test clean launches.

[user data](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/user-data.html) · [ec2 launch templates](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-launch-templates.html) · [AMIs](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html) · [monitoring system instance status check](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)

## Case EC417

[EC417 · The monthly EC2 bill rises after shutting down several servers. How would you investigate?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec417)

**Scope** — The visible compute fleet is smaller but billing remains high. Compare billing periods and actual service line items to avoid assuming compute alone.

**P · Evidence commands**

```bash
aws ec2 describe-instances --filters Name=instance-state-name,Values=stopped --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-volumes --filters Name=status,Values=available --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Inventory may identify candidates, not authority to delete; reconcile actual billing categories.

**Mitigate · C** — Check whether instances are stopped rather than terminated, retained volumes, snapshots, public IPv4 addresses, other attached services and purchasing commitments. Review ownership and retention requirements before proposing cleanup. Evaluate rightsizing and remove only explicitly approved unneeded resources with recovery and data policy checks.

**Rollback** — Stop cleanup on uncertain ownership, recovery dependencies or retention obligations.

**Verify** — Verify resource changes, billing trends and service objectives; bill reporting may lag.

**Prevent** — Track tags, budgets, inventory and periodic ownership reviews.

[pricing](https://aws.amazon.com/ec2/pricing/) · [Stop_Start](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Stop_Start.html) · [terminating instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html) · [what is ebs](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html) · [ebs snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html) · [elastic ip addresses eip](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/elastic-ip-addresses-eip.html)

## Case EC418

[EC418 · A new EC2 instance cannot read from S3 although the expected role is attached. How do you diagnose from the host?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec418)

**Scope** — Bootstrap or workload AWS API access fails. Confirm application identity and exact AccessDenied or credential retrieval error.

**P · Evidence commands**

```bash
aws sts get-caller-identity;
aws ec2 describe-instances --instance-ids "${APPROVED_INSTANCE_ID:?set approved instance id}" --query 'Reservations[].Instances[].{Profile:IamInstanceProfile,Metadata:MetadataOptions}' --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — Unexpected STS principal suggests credential selection before policy debugging; do not print metadata credentials.

**Mitigate · C** — From approved isolated guest management path inspect selected role/profile and SDK credential-provider behavior without dumping credentials; use STS caller identity from actual workload environment if authorized. Check metadata settings, SDK support and effective permission/resource conditions. Correct narrow role or workload configuration only after confirming principal.

**Rollback** — Undo broad permissions or insecure metadata downgrade; retain least privilege.

**Verify** — Test intended read and a negative unauthorized action using correct identity.

**Prevent** — Use instance roles, supported SDK and explicit permission tests in deploy preflight.

[iam roles for amazon ec2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html) · [configuring instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) · [instancedata data retrieval](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) · [session manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [get caller identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Case EC419

[EC419 · An EC2 launch fails intermittently with insufficient capacity. What is your approach?](../interview-questions/aws-ec2-scenarios-and-tricky.md#ec419)

**Scope** — A deploy cannot launch required instances of a specific type in one AZ. Verify exact failure and whether existing service capacity is stable.

**P · Evidence commands**

```bash
aws ec2 describe-instance-type-offerings --location-type availability-zone --filters "Name=instance-type,Values=${APPROVED_INSTANCE_TYPE:?set approved instance type}" "Name=location,Values=${APPROVED_AZ:?set approved az}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}";
aws ec2 describe-images --image-ids "${APPROVED_AMI_ID:?set approved ami id}" --profile "${APPROVED_PROFILE:?set approved profile}" --region "${APPROVED_REGION:?set approved region}"
```

**Interpret** — An offered type is not guaranteed immediately available capacity; exact failed-launch API error is primary.

**Mitigate · C** — Distinguish capacity from service quota, IAM or template compatibility failures. Explore approved compatible types/AZs or capacity reservation for critical compute, accounting for data locality and application needs. Do not repeatedly create instances without cost guardrails or shift stateful storage blindly.

**Rollback** — Keep current healthy fleet and revert unsuitable template changes if capacity or compatibility worsens.

**Verify** — Verify intended instances launch, boot, health and workload capacity before expansion.

**Prevent** — Use flexible capacity choices where possible and tested AZ recovery planning.

[ec2 capacity reservations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-reservations.html) · [instance types](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html) · [using regions availability zones](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html) · [ec2 instance launch parameters](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-launch-parameters.html) · [using spot instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html) · [describe instance type offerings](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-instance-type-offerings.html)
