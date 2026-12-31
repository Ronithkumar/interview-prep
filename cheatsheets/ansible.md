# Ansible · Operational debugging cheatsheet

[Home](../README.md) · [Concepts](../interview-questions/ansible.md) · [Scenarios](../interview-questions/ansible-scenarios-and-tricky.md) · [Safety guide](README.md)

Review playbook code, resolved inventory and privileges before any remote call. Check mode cannot guarantee absence of mutations. Protect secret-bearing diffs and do not bypass host-key checking, use broad privilege escalation or force handlers as a first fix.

## Quick evidence commands (authorized lab only)

Use reviewed `inventory.ini` and `site.yml` files and the explicitly approved `lab` group. Inventory plugins can contact external systems. Preview can execute tasks that override check mode; review the tasks before running this example. Do not publish rendered diffs or inventory values containing secrets.

```bash
ansible-inventory -i inventory.ini --graph
ansible-playbook -i inventory.ini site.yml --syntax-check
ansible-playbook -i inventory.ini site.yml --limit lab --list-hosts
```

After confirming scope and reviewing check-mode behavior, preview supported changes on the disposable group:

```bash
ansible-playbook -i inventory.ini site.yml --limit lab --check --diff
```

## Find the symptom

- [A role restarts a service on every run. What next?](#case-an401)
- [Ansible reports UNREACHABLE for only one host. How do you start?](#case-an402)
- [A playbook modifies the wrong environment. What should you do?](#case-an403)
- [A configuration file changed but the service did not reload after a later task failed. What next?](#case-an404)
- [A playbook succeeds in check mode but fails during the real run. What next?](#case-an405)
- [A role's file permission differs between Debian and RHEL targets. How do you triage?](#case-an406)
- [A rolling update takes several web servers offline at once. What next?](#case-an407)
- [A secret appeared in the rendered diff or CI logs. How do you respond?](#case-an408)
- [A one-time database operation runs once for each serial batch. What do you do?](#case-an409)

## Case AN401

[AN401 · A role restarts a service on every run. What next?](../interview-questions/ansible-scenarios-and-tricky.md#an401)

**Scope** — Identify which service restarts, the first task reporting changed and whether the restart is necessary.

**R/P · Evidence and commands** — Inspect task recap, first changed task, redacted template diff and handler notification logs.

**Interpret** — Repeated changed may arise from volatile rendered data or unconditional command behavior.

**Mitigate · C** — Compare generated config bytes and input variables over two runs. Remove volatile values such as unnecessary timestamps, use resource-aware modules and notify a handler only when real config changes. Validate candidate config and test the role twice on a canary.

**Rollback** — Restore last known-good role and config if the canary loses readiness.

**Verify** — Second run has no unintended change or restart; required real changes still notify handler.

**Prevent** — Keep a convergence test in disposable CI inventory.

[playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) · [template_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

## Case AN402

[AN402 · Ansible reports UNREACHABLE for only one host. How do you start?](../interview-questions/ansible-scenarios-and-tricky.md#an402)

**Scope** — Confirm intended host identity, inventory address and whether the failure is connection or task execution.

**R/P · Evidence and commands** — Read inventory host details privately and exact UNREACHABLE error; use only approved connection diagnostics.

**Interpret** — Authentication, DNS, firewall and host-key failures require different corrections.

**Mitigate · C** — Compare sanitized error and approved SSH settings, host reachability, bastion route, identity and known host verification. Check connection from the same authorized control node, and distinguish network timeout from authentication. Fix the narrow verified cause rather than disabling SSH security.

**Rollback** — Restore previous connection settings if the correction opens broader access or targets the wrong host.

**Verify** — Authorized connection check succeeds and role can perform its intended non-destructive verification.

**Prevent** — Track inventory address and host key changes with reviewed records.

[connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html) · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)

## Case AN403

[AN403 · A playbook modifies the wrong environment. What should you do?](../interview-questions/ansible-scenarios-and-tricky.md#an403)

**Scope** — Stop further rollout immediately and record affected hosts and operations without making speculative changes.

**R/P · Evidence and commands** — Review inventory sources, resolved host list and run parameters in authorized records.

**Interpret** — A matching hostname can exist in different environments; verify independent identity.

**Mitigate · C** — Compare selected inventory, limit, dynamic plugin credentials and variable overrides with approved target. Determine actual applied changes and coordinate recovery with environment owner. Correct inventory guard and add preflight verification before reenabling production operations.

**Rollback** — Recover only affected resources using known-safe config/backup; avoid reversing unrelated changes.

**Verify** — Actual target identity matches approval, affected service is healthy and negative scope checks prevent cross-environment changes.

**Prevent** — Use explicit environment inventories, reviewed limits and target identity assertions.

[intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html) · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html) · [general_precedence](https://docs.ansible.com/ansible/latest/reference_appendices/general_precedence.html)

## Case AN404

[AN404 · A configuration file changed but the service did not reload after a later task failed. What next?](../interview-questions/ansible-scenarios-and-tricky.md#an404)

**Scope** — Identify the notification, later failed task and actual config/service state.

**R/P · Evidence and commands** — Inspect task ordering, changed results, notify log, failure and current runtime configuration.

**Interpret** — A notified handler does not prove it executed.

**Mitigate · C** — Review handlers and failure behavior. Validate new config before deciding whether to run a controlled reload; don't force handlers blindly against partial state. Fix the blocking failure or restore prior compatible config in canary and verify the handler path.

**Rollback** — Restore previous valid config if current candidate is incomplete or invalid.

**Verify** — Runtime service actually loads the intended config and critical request passes.

**Prevent** — Use config validation and explicit failure-aware handler/recovery design.

[playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html) · [playbooks_blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html)

## Case AN405

[AN405 · A playbook succeeds in check mode but fails during the real run. What next?](../interview-questions/ansible-scenarios-and-tricky.md#an405)

**Scope** — Stop further rollout and capture first actual failed task and dependency state.

**R/P · Evidence and commands** — Review check-mode task results, module docs and first real-run error.

**Interpret** — Check mode is simulation, not a substitute for real environment validation.

**Mitigate · C** — Identify unsupported check-mode tasks, conditional registered outputs and check_mode overrides; compare preview to real module behavior in a disposable host. Correct task order and preconditions, then test actual execution safely.

**Rollback** — Recover any partial changes with known-compatible procedure, not automatic broad reversal.

**Verify** — Actual isolated run passes and second run converges; preview limitations are documented.

**Prevent** — Test both preview and bounded real execution.

[playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html) · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

## Case AN406

[AN406 · A role's file permission differs between Debian and RHEL targets. How do you triage?](../interview-questions/ansible-scenarios-and-tricky.md#an406)

**Scope** — Identify affected platform, actual ownership/mode and expected state from the role contract.

**R/P · Evidence and commands** — Review OS facts, redacted effective vars, file ownership and security context.

**Interpret** — Different OS account mapping or policy can explain actual access errors.

**Mitigate · C** — Inspect gathered facts, role vars, module behavior and any platform security controls. Compare resolved configuration for each OS in a reviewed inventory. Correct role mapping or desired file identity only where necessary and test both platforms.

**Rollback** — Restore previous compatible file settings if service access breaks; avoid blanket chmod changes.

**Verify** — Expected file access works and unintended readers remain denied across supported hosts.

**Prevent** — Maintain platform-specific fixtures and clear data ownership.

[playbooks_vars_facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html) · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [playbooks_reuse_roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)

## Case AN407

[AN407 · A rolling update takes several web servers offline at once. What next?](../interview-questions/ansible-scenarios-and-tricky.md#an407)

**Scope** — Stop remaining batches and identify healthy capacity and affected users.

**R/P · Evidence and commands** — Inspect batch membership, handler events, load balancer targets, rollout logs and health data.

**Interpret** — Check actual serving capacity rather than just Ansible successful-task counts.

**Mitigate · C** — Check serial, forks, throttle and delegated load balancer operations separately. Restore safe capacity through approved recovery, then validate single-batch drain/update/check/rejoin flow. Ensure subsequent hosts do not progress if readiness or user probes fail.

**Rollback** — Restore last compatible server config for affected batch if necessary; keep healthy targets online.

**Verify** — Critical user requests pass and capacity remains above the defined safety threshold during rollout.

**Prevent** — Test negative rollout gates and service drain/rejoin at each batch.

[playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

## Case AN408

[AN408 · A secret appeared in the rendered diff or CI logs. How do you respond?](../interview-questions/ansible-scenarios-and-tricky.md#an408)

**Scope** — Constrain access to the affected records and identify credential scope without copying its value.

**R/P · Evidence and commands** — Review authorized log access, redacted task context and approved revocation record.

**Interpret** — A secret that appears in logs may have been copied before log cleanup.

**Mitigate · C** — Notify the authorized owner, revoke or rotate exposed secret as needed, and review potential access. Remove sensitive logging and configure no_log/diff false for appropriate tasks; test with synthetic credentials. Vault encrypts source data but does not protect arbitrary decrypted output.

**Rollback** — Restore approved replacement access, not the exposed credential.

**Verify** — Old credential is invalid, replacement works and shared output contains no synthetic secret.

**Prevent** — Keep sensitive data out of task names, debug output and retained diff artifacts.

[vault](https://docs.ansible.com/ansible/latest/vault_guide/vault.html) · [logging](https://docs.ansible.com/ansible/latest/reference_appendices/logging.html) · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

## Case AN409

[AN409 · A one-time database operation runs once for each serial batch. What do you do?](../interview-questions/ansible-scenarios-and-tricky.md#an409)

**Scope** — Pause the play and check migration state and effects before another batch executes.

**R/P · Evidence and commands** — Compare serial batch IDs, run_once task result and approved migration ledger.

**Interpret** — Repeated run_once per batch can be expected documented behavior, not a tool bug.

**Mitigate · C** — Identify use of run_once with serial and whether delegated operation is safe to repeat. Coordinate with database owner, inspect migration ledger and correct design with an explicitly single-host/single-operation play or independent authorization. Use compatible idempotency controls where possible.

**Rollback** — Do not rerun or reverse a partly applied migration without compatibility and data-loss assessment.

**Verify** — The operation's intended effect is verified once and remaining deployment proceeds safely.

**Prevent** — Treat shared mutable operations separately from host-level tasks and test batch behavior.

[playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)
