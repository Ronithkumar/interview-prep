# Ansible · 16 scenario and tricky questions

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/ansible.md) · [Concepts](ansible.md)

These hypothetical incidents are original practice; do not claim them as personal employment experience.

## Topic guide

<a name="scenarios"></a><a name="tricky"></a>
[Practice labs](#labs)
- [1. Convergence, configuration and handler failures](#topic-1) · 8 questions · [Scenarios](#an401) / [Tricky questions](#an501)
- [2. Inventory, access, secret safety and rollout](#topic-2) · 8 questions · [Scenarios](#an402) / [Tricky questions](#an504)

<a name="topic-1"></a>
## 1. Convergence, configuration and handler failures

**Scenarios**

<a name="an401"></a>
### 1. A role restarts a service on every run. What next?

**Situation and task**

Identify which service restarts, the first task reporting changed and whether the restart is necessary.

**Action**

Compare generated config bytes and input variables over two runs. Remove volatile values such as unnecessary timestamps, use resource-aware modules and notify a handler only when real config changes. Validate candidate config and test the role twice on a canary.

**Result to verify**

Second run has no unintended change or restart; required real changes still notify handler.

**Rollback boundary**

Restore last known-good role and config if the canary loses readiness.

**Follow-up — Should changed_when false be added to every task?**

No; it masks genuine changes and can suppress required handlers.

**Prevent recurrence**

Keep a convergence test in disposable CI inventory.

[Commands and interpretation](../cheatsheets/ansible.md#case-an401)

*References:* P0 · Original scenario · [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) · [template_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an404"></a>
### 2. A configuration file changed but the service did not reload after a later task failed. What next?

**Situation and task**

Identify the notification, later failed task and actual config/service state.

**Action**

Review handlers and failure behavior. Validate new config before deciding whether to run a controlled reload; don't force handlers blindly against partial state. Fix the blocking failure or restore prior compatible config in canary and verify the handler path.

**Result to verify**

Runtime service actually loads the intended config and critical request passes.

**Rollback boundary**

Restore previous valid config if current candidate is incomplete or invalid.

**Follow-up — Can --force-handlers always solve it?**

No; it can run handlers against incomplete changes and unreachable hosts may still block them.

**Prevent recurrence**

Use config validation and explicit failure-aware handler/recovery design.

[Commands and interpretation](../cheatsheets/ansible.md#case-an404)

*References:* P0 · Original scenario · [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html) · [playbooks_blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html)

<a name="an405"></a>
### 3. A playbook succeeds in check mode but fails during the real run. What next?

**Situation and task**

Stop further rollout and capture first actual failed task and dependency state.

**Action**

Identify unsupported check-mode tasks, conditional registered outputs and check_mode overrides; compare preview to real module behavior in a disposable host. Correct task order and preconditions, then test actual execution safely.

**Result to verify**

Actual isolated run passes and second run converges; preview limitations are documented.

**Rollback boundary**

Recover any partial changes with known-compatible procedure, not automatic broad reversal.

**Follow-up — Why might a package step pass only in preview?**

Preview may skip an actual repository operation or dependency check.

**Prevent recurrence**

Test both preview and bounded real execution.

[Commands and interpretation](../cheatsheets/ansible.md#case-an405)

*References:* P0 · Original scenario · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html) · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

<a name="an406"></a>
### 4. A role's file permission differs between Debian and RHEL targets. How do you triage?

**Situation and task**

Identify affected platform, actual ownership/mode and expected state from the role contract.

**Action**

Inspect gathered facts, role vars, module behavior and any platform security controls. Compare resolved configuration for each OS in a reviewed inventory. Correct role mapping or desired file identity only where necessary and test both platforms.

**Result to verify**

Expected file access works and unintended readers remain denied across supported hosts.

**Rollback boundary**

Restore previous compatible file settings if service access breaks; avoid blanket chmod changes.

**Follow-up — Can a numeric UID always represent the same user on all machines?**

No; resolve appropriate service identity for each target.

**Prevent recurrence**

Maintain platform-specific fixtures and clear data ownership.

[Commands and interpretation](../cheatsheets/ansible.md#case-an406)

*References:* P0 · Original scenario · [playbooks_vars_facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html) · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [playbooks_reuse_roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)

**Tricky questions**

<a name="an501"></a>
### 5. Can you fix noisy output with changed_when false everywhere?

**Interview answer**

No. Changed results are meaningful, including for triggering handlers or reporting drift. Setting changed_when false everywhere hides genuine resource changes and can prevent required restart or reload operations. I choose idempotent modules or accurate change conditions, then verify an actual change triggers the expected handler and a repeated identical run stays unchanged.

**Follow-up — Can changed_when false be valid for a read-only probe?**

Yes; if the task truly cannot change the managed resource.

*References:* P1 · Documentation-based · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html) · [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

<a name="an502"></a>
### 6. Does check mode guarantee no changes?

**Interview answer**

No. Check mode simulates supported changes, but some tasks skip, behave differently or may explicitly execute with check_mode false. Delegated or custom actions can also have their own semantics. I review the playbook and modules before invoking it even in check mode, limit it to an authorized target and suppress sensitive diffs. A live disposable test is required for behavior the preview cannot prove.

**Follow-up — Does syntax-check contact each managed target?**

Not the same as executing a play; plugins/inventory may still load depending on configuration.

*References:* P1 · Documentation-based · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

<a name="an503"></a>
### 7. Is ignore_errors equivalent to a successful task?

**Interview answer**

No. It allows some failed task outcomes to be ignored for progression, but it does not repair the underlying failure. It also does not cover all failure conditions, such as certain unreachable or parser errors. I use it only when failure is expected and supplied checks verify safe outcome. Required deployment gates should not be broadly suppressed.

**Follow-up — How do you make an expected result accurate?**

Use an explicit failed_when condition based on actual operation semantics.

*References:* P1 · Documentation-based · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an506"></a>
### 8. Does a role automatically roll back all completed tasks when one fails?

**Interview answer**

No. Ansible is task-oriented; earlier operations may already have modified the host when a later task fails. Blocks and rescue tasks can implement specific recovery behavior, but they are not a general transactional rollback. I inspect the current actual state and choose a recovery action that restores compatible configurations or safely completes the change.

**Follow-up — What about unreachable hosts?**

Their recovery may require re-establishing authorized connectivity and verifying actual state.

*References:* P1 · Documentation-based · [playbooks_blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="topic-2"></a>
## 2. Inventory, access, secret safety and rollout

**Scenarios**

<a name="an402"></a>
### 9. Ansible reports UNREACHABLE for only one host. How do you start?

**Situation and task**

Confirm intended host identity, inventory address and whether the failure is connection or task execution.

**Action**

Compare sanitized error and approved SSH settings, host reachability, bastion route, identity and known host verification. Check connection from the same authorized control node, and distinguish network timeout from authentication. Fix the narrow verified cause rather than disabling SSH security.

**Result to verify**

Authorized connection check succeeds and role can perform its intended non-destructive verification.

**Rollback boundary**

Restore previous connection settings if the correction opens broader access or targets the wrong host.

**Follow-up — Should I disable host key checking to get through?**

No; verify legitimate host-key changes using trusted records.

**Prevent recurrence**

Track inventory address and host key changes with reviewed records.

[Commands and interpretation](../cheatsheets/ansible.md#case-an402)

*References:* P0 · Original scenario · [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html) · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)

<a name="an403"></a>
### 10. A playbook modifies the wrong environment. What should you do?

**Situation and task**

Stop further rollout immediately and record affected hosts and operations without making speculative changes.

**Action**

Compare selected inventory, limit, dynamic plugin credentials and variable overrides with approved target. Determine actual applied changes and coordinate recovery with environment owner. Correct inventory guard and add preflight verification before reenabling production operations.

**Result to verify**

Actual target identity matches approval, affected service is healthy and negative scope checks prevent cross-environment changes.

**Rollback boundary**

Recover only affected resources using known-safe config/backup; avoid reversing unrelated changes.

**Follow-up — Does --limit alone prove correct inventory?**

No; it narrows matching hosts within the chosen inventory.

**Prevent recurrence**

Use explicit environment inventories, reviewed limits and target identity assertions.

[Commands and interpretation](../cheatsheets/ansible.md#case-an403)

*References:* P0 · Original scenario · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html) · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html) · [general_precedence](https://docs.ansible.com/ansible/latest/reference_appendices/general_precedence.html)

<a name="an407"></a>
### 11. A rolling update takes several web servers offline at once. What next?

**Situation and task**

Stop remaining batches and identify healthy capacity and affected users.

**Action**

Check serial, forks, throttle and delegated load balancer operations separately. Restore safe capacity through approved recovery, then validate single-batch drain/update/check/rejoin flow. Ensure subsequent hosts do not progress if readiness or user probes fail.

**Result to verify**

Critical user requests pass and capacity remains above the defined safety threshold during rollout.

**Rollback boundary**

Restore last compatible server config for affected batch if necessary; keep healthy targets online.

**Follow-up — Does serial 1 alone always preserve availability?**

No; one host can still be critical, or a delegated operation may affect others.

**Prevent recurrence**

Test negative rollout gates and service drain/rejoin at each batch.

[Commands and interpretation](../cheatsheets/ansible.md#case-an407)

*References:* P0 · Original scenario · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an408"></a>
### 12. A secret appeared in the rendered diff or CI logs. How do you respond?

**Situation and task**

Constrain access to the affected records and identify credential scope without copying its value.

**Action**

Notify the authorized owner, revoke or rotate exposed secret as needed, and review potential access. Remove sensitive logging and configure no_log/diff false for appropriate tasks; test with synthetic credentials. Vault encrypts source data but does not protect arbitrary decrypted output.

**Result to verify**

Old credential is invalid, replacement works and shared output contains no synthetic secret.

**Rollback boundary**

Restore approved replacement access, not the exposed credential.

**Follow-up — Does Vault encryption protect a printed decrypted variable?**

No; runtime output needs separate controls.

**Prevent recurrence**

Keep sensitive data out of task names, debug output and retained diff artifacts.

[Commands and interpretation](../cheatsheets/ansible.md#case-an408)

*References:* P0 · Original scenario · [vault](https://docs.ansible.com/ansible/latest/vault_guide/vault.html) · [logging](https://docs.ansible.com/ansible/latest/reference_appendices/logging.html) · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

<a name="an409"></a>
### 13. A one-time database operation runs once for each serial batch. What do you do?

**Situation and task**

Pause the play and check migration state and effects before another batch executes.

**Action**

Identify use of run_once with serial and whether delegated operation is safe to repeat. Coordinate with database owner, inspect migration ledger and correct design with an explicitly single-host/single-operation play or independent authorization. Use compatible idempotency controls where possible.

**Result to verify**

The operation's intended effect is verified once and remaining deployment proceeds safely.

**Rollback boundary**

Do not rerun or reverse a partly applied migration without compatibility and data-loss assessment.

**Follow-up — Is run_once a guarantee across concurrent playbook processes?**

No; concurrency and external locking need separate design.

**Prevent recurrence**

Treat shared mutable operations separately from host-level tasks and test batch behavior.

[Commands and interpretation](../cheatsheets/ansible.md#case-an409)

*References:* P0 · Original scenario · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

**Tricky questions**

<a name="an504"></a>
### 14. Does ansible.builtin.ping send ICMP packets?

**Interview answer**

No. It is an Ansible connectivity and module-execution check for supported managed nodes, usually returning pong when the configured connection and runtime conditions work. It is not a network ICMP echo or proof every application dependency is reachable. I combine it with relevant authorized network and service probes when diagnosing failures.

**Follow-up — Can ICMP pass while Ansible ping fails?**

Yes; SSH authentication, interpreter, permissions or other connection settings can fail.

*References:* P1 · Documentation-based · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)

<a name="an505"></a>
### 15. Does no_log guarantee nothing sensitive is ever exposed?

**Interview answer**

No. No_log helps suppress sensitive task output, but other tasks, callbacks, custom plugins, debugging and rendered artifacts can still expose secrets. Vault protects certain data at rest, not every use after decryption. I avoid printing secrets, scope access and test output handling with synthetic data instead of trusting one flag.

**Follow-up — Should debugging print all host variables?**

No; inspect only required non-sensitive fields and keep output protected.

*References:* P1 · Documentation-based · [logging](https://docs.ansible.com/ansible/latest/reference_appendices/logging.html) · [vault](https://docs.ansible.com/ansible/latest/vault_guide/vault.html)

<a name="an507"></a>
### 16. Does increasing forks guarantee faster configuration deployment?

**Interview answer**

No. More controller workers can increase parallelism but managed-node capacity, shared APIs, network limits and stateful dependencies can become bottlenecks. Raising concurrency can also break rolling availability expectations. I measure queue and task duration, use appropriate serial and throttle controls and validate service health rather than maximizing parallelism without evidence.

**Follow-up — Can two delegated tasks overwrite the same file concurrently?**

Yes; serialize or design a safe single-writer workflow.

*References:* P1 · Documentation-based · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

## Labs

The fixture is a simple Python model, not Ansible execution. Only a temporary file and fictional host names are used.

### Lab 1. Convergence and real change

```bash
python3 tools/check_ansible_convergence.py
```

Predict the changed flag on first write, same desired content and later actual update. The test demonstrates why a handler should be tied to genuine change. A real module may report differently depending on its contract; Ansible is not installed here.

### Lab 2. Protect target scope and batch size

The fixture rejects an unexpected or empty target set and illustrates serial batches. In an authorized disposable inventory, separately test a role with a passing and deliberately failing batch and check actual service readiness. No hosts or SSH sessions are used by this fixture.

[Home](../README.md) · [Concepts](ansible.md) · [Scenarios and tricky](ansible-scenarios-and-tricky.md) · [Debug](../cheatsheets/ansible.md)
