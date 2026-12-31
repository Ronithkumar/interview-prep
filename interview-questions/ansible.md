# Ansible · 27 interview questions

<!-- expanded-subject: ansible -->

[Home](../README.md) · [Speaking guide](../SPEAKING.md) · [Debug](../cheatsheets/ansible.md) · [Scenarios and tricky](ansible-scenarios-and-tricky.md)

Read inventory and modules first, then variables, handlers and convergence. Finish with check mode limits, privilege, failure boundaries and safe rolling updates.

## Topic guide

[Quick revision](#quick-revision) · [References](#references)

<a name="scenario"></a><a name="tricky"></a><a name="debugging"></a>
The former practice sections are available in the [scenario and tricky page](ansible-scenarios-and-tricky.md) and [debugging guide](../cheatsheets/ansible.md).
- [1. Ansible foundations, inventory and reusable content](#topic-1) · 9 questions · [Basic](#an101) / [Intermediate](#an211) / [Advanced](#an306)
- [2. Variables, modules and configuration state](#topic-2) · 9 questions · [Basic](#an107) / [Intermediate](#an202)
- [3. Validation, privilege and rolling operations](#topic-3) · 9 questions · [Intermediate](#an201) / [Advanced](#an301)

<a name="topic-1"></a>
## 1. Ansible foundations, inventory and reusable content

**Basic**

<a name="basic"></a>
<a name="an101"></a>
### 1. What makes an Ansible task idempotent?

**Interview answer**

An idempotent task brings a resource to the desired state and does not make unnecessary changes on repeated runs. For example a package module with state present checks whether installation is needed instead of blindly reinstalling every run. I prefer resource-aware modules and verify a second run produces no unexpected change. Shell commands often need an explicit precondition or different module to achieve the same result.

**Follow-up — Does the word changed guarantee a task is not idempotent?**

No; the first run may legitimately make a change.

*References:* P0 · Documentation-based · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html) · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [command_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/command_module.html)

<a name="an102"></a>
### 2. What is Ansible and how does agentless automation work?

**Interview answer**

Ansible automates configuration and operations by executing tasks against an inventory of managed nodes. Common Linux targets use SSH and supported modules, with Python available for many module operations; other connection plugins and platforms differ. It normally does not require a persistent Ansible agent on each target. I still need correct network access, authentication, interpreter compatibility and permissions.

**Follow-up — Is every Ansible task remote?**

No; tasks can run locally or be delegated to another host.

*References:* P0 · Documentation-based · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html) · [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)

<a name="an103"></a>
### 3. What are inventory, playbook, play and task?

**Interview answer**

Inventory identifies target hosts and groups, a playbook contains one or more plays, and each play maps selected hosts to tasks. A task invokes a module to reach a specific state or perform an operation. For example a web-server play may target a web group, install a package, configure a file and notify a service handler. I inspect the resolved inventory before executing changes.

**Follow-up — Can a host belong to several groups?**

Yes; group relationships and variable resolution matter.

*References:* P0 · Documentation-based · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html) · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

<a name="an104"></a>
### 4. What is a module versus a role?

**Interview answer**

A module is a unit of functionality that performs an operation, usually with declared arguments and result data. A role organizes related tasks, defaults, variables, templates, files and handlers into reusable structure. For example a web role can call package, template and service modules. I use roles to keep automation reviewable rather than copy the same tasks across environments.

**Follow-up — Do roles automatically isolate all variables?**

No; their exposure depends on inclusion and variable rules.

*References:* P0 · Documentation-based · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [playbooks_reuse_roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)

<a name="an105"></a>
### 5. What is a collection and why use fully qualified module names?

**Interview answer**

A collection packages Ansible content such as modules, plugins, roles and documentation. A fully qualified collection name identifies a specific module namespace, avoiding collisions with similarly named modules. For example I use ansible.builtin.template for the built-in template module. In CI I pin compatible collection versions and ansible-core so a job does not suddenly run different module behavior.

**Follow-up — Does ansible-core include every community collection?**

No; install and manage required collections using reviewed dependencies.

*References:* P0 · Documentation-based · [index](https://docs.ansible.com/ansible/latest/collections_guide/index.html) · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html)

<a name="an106"></a>
### 6. What is the difference between static and dynamic inventory?

**Interview answer**

A static inventory lists hosts or groups in a maintained file. Dynamic inventory uses plugins or other supported sources to discover current infrastructure and produce groups. For changing EC2 fleets, dynamic inventory can reflect current instances and tags. I validate the selected account, Region, plugin filter and resolved host list before applying a role, because discovery can unintentionally expand scope.

**Follow-up — Does dynamic inventory automatically authenticate to every cloud?**

No; plugin configuration and authorized credentials determine access.

*References:* P0 · Documentation-based · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)

<a name="an109"></a>
### 7. How is Ansible different from Terraform?

**Interview answer**

Terraform usually manages infrastructure resource lifecycle through configuration and state, while Ansible commonly configures hosts and performs operational tasks without a Terraform-style persistent state model. They overlap: Ansible can call cloud APIs and Terraform can provision some configurations. I choose based on the resource owner and lifecycle; for EC2 I might use Terraform for networking/instances and Ansible for OS configuration.

**Follow-up — Should both tools manage the same property independently?**

No; define a clear owner to avoid competing drift.

*References:* P0 · Original on a reported topic · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html) · [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html) · [E54](../research/INTERVIEW-EXPERIENCES.md#e54)

**Intermediate**

<a name="an211"></a>
### 8. What is the difference between imports and includes?

**Interview answer**

Imports are generally static reuse processed during parsing, while includes are dynamic and evaluated as execution reaches them. That affects conditions, loops and how tags or task attributes propagate. I use an import for a known fixed task structure and an include for runtime selection. Exact behavior depends on the specific role or task keyword, so test the intended path.

**Follow-up — Can a dynamic include be skipped conditionally?**

Yes; its selection is evaluated at runtime.

*References:* P1 · Documentation-based · [playbooks_reuse](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse.html) · [playbooks_reuse_roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html) · [playbooks_tags](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_tags.html)

**Advanced**

<a name="an306"></a>
### 9. How do you manage Ansible interpreter and dependency differences?

**Interview answer**

A connection may succeed but most Python-based modules need a compatible interpreter on the managed node. I inspect ansible-core, pinned collections, target OS and interpreter discovery instead of installing packages arbitrarily. I choose compatible managed-node setup and test role behavior on supported OS versions. For early bootstrap certain modules do not require Python, but their behavior and risks differ.

**Follow-up — Does every module require remote Python?**

No; raw and some connection or network paths differ.

*References:* P1 · Documentation-based · [interpreter_discovery](https://docs.ansible.com/ansible/latest/reference_appendices/interpreter_discovery.html) · [index](https://docs.ansible.com/ansible/latest/collections_guide/index.html) · [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)

<a name="topic-2"></a>
## 2. Variables, modules and configuration state

**Basic**

<a name="an107"></a>
### 10. What are facts and registered variables?

**Interview answer**

Facts are information gathered about managed hosts, such as distribution or interfaces, while registered variables contain the result of a task, such as command output or changed status. I use facts to choose platform-specific tasks and register results for later conditional decisions. Facts can be stale or disabled; avoid assuming a cached result reflects current host state.

**Follow-up — Where is a registered result normally scoped?**

To its executing inventory host, subject to delegation and task behavior.

*References:* P0 · Documentation-based · [playbooks_vars_facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html) · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html)

<a name="an108"></a>
### 11. What do handlers do?

**Interview answer**

Handlers run operations when another task reports changed and notifies them. A common pattern is rendering a service configuration and notifying a restart or reload only if content changed. Multiple notifications of a handler are generally deduplicated until handlers are run. I design notifications around real change, validate generated configuration and make sure the service can restart safely.

**Follow-up — Does notify mean immediate execution?**

Normally handlers run at defined points; meta flush_handlers can run notified handlers earlier.

*References:* P0 · Documentation-based · [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

<a name="an110"></a>
### 12. How do command and shell modules differ?

**Interview answer**

The command module executes the given program without passing it through a shell, so shell operators such as pipes and redirection are not interpreted. The shell module explicitly invokes shell semantics. I use a resource-aware module first, then command with safe arguments if necessary, and shell only when its behavior is needed. I avoid constructing shell code from untrusted data.

**Follow-up — How can a command report idempotent behavior?**

Use applicable creates/removes guards or explicitly verify resource state.

*References:* P0 · Documentation-based · [command_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/command_module.html) · [shell_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/shell_module.html)

**Intermediate**

<a name="an202"></a>
### 13. How do Ansible variables and precedence affect configuration?

**Interview answer**

A variable can be defined in inventory, role defaults, play vars, task context or other sources. Ansible applies precedence rules; extra vars generally have very high precedence. I choose clear ownership for environment-specific values and keep role defaults reusable. If a host uses an unexpected value I trace where it was set and check sanitized effective variables rather than adding another override.

**Follow-up — Are environment variables always the strongest configuration source?**

No; configuration settings and playbook variables have different precedence rules.

*References:* P1 · Documentation-based · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html) · [general_precedence](https://docs.ansible.com/ansible/latest/reference_appendices/general_precedence.html)

<a name="an203"></a>
### 14. What are group_vars and host_vars?

**Interview answer**

Group variables apply to inventory groups while host variables target individual hosts. They let a common role use environment or host-specific configuration without duplicating tasks. I use sensible defaults and only host-level exceptions when necessary, because overlapping groups and precedence can produce unexpected values. Sensitive values should be managed through an approved secret mechanism.

**Follow-up — Can a variable be defined by two groups?**

Yes; inspect group hierarchy and resolution to identify which applies.

*References:* P1 · Documentation-based · [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html) · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html)

<a name="an204"></a>
### 15. How do register, when and loops work together?

**Interview answer**

Register captures the result of a task and when applies a condition before a task runs. Loops iterate a task over selected input items and often record multiple results. For example I can check whether a feature exists before configuring it. I handle skipped or missing results explicitly and prefer resource-aware module operations over unnecessary command probes.

**Follow-up — What happens when a registered loop result has several items?**

Inspect its results list and relevant member fields rather than assuming a single return code.

*References:* P1 · Documentation-based · [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html) · [playbooks_loops](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_loops.html)

<a name="an205"></a>
### 16. How do changed_when and failed_when differ?

**Interview answer**

Changed_when determines whether a task result should count as a change, which can trigger notifications. Failed_when determines when Ansible marks the task as failed. Both should reflect actual resource and command behavior, not hide inconvenient output. For example a read-only version check can be unchanged while a command error still fails. I test both normal and error cases.

**Follow-up — Do lists of failed_when conditions mean OR automatically?**

No; list conditions are combined with AND; use an explicit or expression where intended.

*References:* P1 · Documentation-based · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an206"></a>
### 17. What is the role of template and validate?

**Interview answer**

The template module renders Jinja-based configuration from variables and transfers the resulting file to the managed host. Its validate argument can run an appropriate validation command against the temporary result before placement. I use stable inputs, protect secret values and notify a handler only on meaningful change. A valid file syntax does not prove the whole application will start.

**Follow-up — Can validate accept arbitrary pipes as shell syntax?**

The module does not invoke a shell for validation; use a reviewed validation program if more logic is needed.

*References:* P1 · Documentation-based · [template_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html)

<a name="an210"></a>
### 18. How do you manage secret values with Ansible Vault?

**Interview answer**

Ansible Vault encrypts sensitive data files or variables at rest and makes them available during authorized playbook execution. I keep vault passwords outside the repository, restrict who can decrypt and use no_log or diff false for sensitive task output. Vault does not automatically protect decrypted data in process memory or every log. Secret rotation and runtime controls still matter.

**Follow-up — Can an encrypted file be safely printed during a run?**

Not after decryption; treat rendered secret content as sensitive.

*References:* P1 · Documentation-based · [vault](https://docs.ansible.com/ansible/latest/vault_guide/vault.html) · [logging](https://docs.ansible.com/ansible/latest/reference_appendices/logging.html)

<a name="topic-3"></a>
## 3. Validation, privilege and rolling operations

**Intermediate**

<a name="intermediate"></a>
<a name="an201"></a>
### 19. When would you use check and diff modes?

**Interview answer**

I use check mode to preview changes from tasks that support simulation, and diff mode to understand expected before/after content where appropriate. For production-related changes I limit the preview to a reviewed inventory slice and suppress sensitive output. I know some tasks cannot simulate and tasks with check_mode false can still run normally, so preview is not a safety guarantee.

**Follow-up — Could --diff expose secrets?**

Yes; use diff false and no_log where necessary and protect output.

*References:* P1 · Documentation-based · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

<a name="an207"></a>
### 20. How do serial, forks and throttle affect rolling updates?

**Interview answer**

Forks limits controller worker processes, serial controls how many inventory hosts form a play batch and throttle caps concurrency for a specific operation. I combine these with health checks and failure limits for safe rolling configuration. For example I might change one web host at a time, verify it serves traffic and then continue. A high fork count doesn't guarantee safe rollout.

**Follow-up — Does serial alone guarantee traffic draining?**

No; implement and verify load balancer and workload readiness steps.

*References:* P1 · Documentation-based · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

<a name="an208"></a>
### 21. What is delegation and when would you use it?

**Interview answer**

Delegation runs a task on a host other than the normal managed inventory target. For example I can use a delegated operation to remove a designated web host from a load balancer before changing it. I pay attention to connection and variable context, and avoid concurrent delegation to a shared file or service. Delegated actions can still mutate external systems and need authorization.

**Follow-up — Can you use delegate_to on every action?**

Not all actions use connections or support delegation; check the action documentation.

*References:* P1 · Documentation-based · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

<a name="an209"></a>
### 22. What does become do and how do you scope privilege escalation?

**Interview answer**

Become changes the effective user for an authorized task, using a configured escalation method such as sudo. I connect with a suitable non-root identity and elevate only necessary operations. Connection authentication and privilege escalation are separate; a successful SSH connection does not imply I can modify a protected file. I avoid broad privileges for arbitrary untrusted tasks.

**Follow-up — Does become true always mean root?**

No; the target user and escalation method are separately configured.

*References:* P1 · Documentation-based · [playbooks_privilege_escalation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_privilege_escalation.html) · [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)

**Advanced**

<a name="advanced"></a>
<a name="an301"></a>
### 23. Why can a dry run be misleading?

**Interview answer**

Some Ansible modules do not support full check mode, and dependent tasks may rely on outputs or resources that the preview never creates. A task can explicitly override check mode to execute normally. I review check-mode support and conditions, protect diffs and then validate on a disposable host using the same role inputs. A clean preview is only one part of release evidence.

**Follow-up — Is --syntax-check the same as check mode?**

No; it checks playbook syntax rather than simulating managed-node operations.

*References:* P1 · Documentation-based · [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html) · [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

<a name="an302"></a>
### 24. How do block, rescue and always support failure handling?

**Interview answer**

A block groups related tasks and can define rescue tasks for certain failed tasks and always tasks for final cleanup. I use it for bounded recovery or restoring temporary changes, while preserving error evidence. Unreachable hosts and invalid task definitions have different failure handling and may not trigger rescue. I do not assume a block rolls back all earlier changes automatically.

**Follow-up — What changes after a successful rescue?**

The play can continue; review recap and verify that recovery actually restored the intended state.

*References:* P1 · Documentation-based · [playbooks_blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an303"></a>
### 25. How do you roll out risky changes safely to a fleet?

**Interview answer**

I define the approved inventory and canary scope, drain traffic where required and use small serial batches. Each batch validates the configuration and real service operation before continuing, with error limits and a compatibility-safe recovery procedure. I avoid assuming a failed host automatically rolls back; the playbook must explicitly implement the needed recovery and report partial state.

**Follow-up — Can a playbook run change all hosts simultaneously by default?**

Tasks can run on multiple hosts in parallel under the chosen strategy, so isolate rollout scope deliberately.

*References:* P1 · Documentation-based · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

<a name="an304"></a>
### 26. What happens to notified handlers when another task fails?

**Interview answer**

Normally a handler notified earlier may not run on a host that fails later in the play, leaving a changed configuration without its required restart. Force-handlers can change this behavior, but unreachable hosts and other failures can still prevent execution. I design configuration validation and recovery carefully and verify actual service state rather than assuming handler execution.

**Follow-up — Is force_handlers always safer?**

No; restarting with a partially configured state may be dangerous.

*References:* P1 · Documentation-based · [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html) · [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)

<a name="an305"></a>
### 27. How do you handle run_once with serial batches?

**Interview answer**

Run_once bypasses the ordinary host loop for the current batch and can apply result data to that batch. With serial it may execute once per batch rather than only once for the entire fleet. I use a deliberately scoped separate play or documented condition when an operation must happen exactly once across all hosts, especially migrations or shared system changes.

**Follow-up — Is run_once itself a distributed lock?**

No; overlapping playbook runs or batches can still cause repeated external effects.

*References:* P1 · Documentation-based · [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html) · [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)

## Quick revision

- [What makes an Ansible task idempotent?](#an101) · [What is the difference between imports and includes?](#an211) · [How do you manage Ansible interpreter and dependency differences?](#an306)
- [What are facts and registered variables?](#an107) · [How do Ansible variables and precedence affect configuration?](#an202)
- [When would you use check and diff modes?](#an201) · [Why can a dry run be misleading?](#an301)

## References

Official technical references reviewed in this chapter.

- [playbooks_intro](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)
- [intro_inventory](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)
- [playbooks_checkmode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [playbooks_handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)
- [playbooks_variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html)
- [general_precedence](https://docs.ansible.com/ansible/latest/reference_appendices/general_precedence.html)
- [playbooks_reuse_roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)
- [index](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/index.html)
- [command_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/command_module.html)
- [shell_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/shell_module.html)
- [template_module](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html)
- [playbooks_error_handling](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_error_handling.html)
- [playbooks_blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html)
- [playbooks_strategies](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_strategies.html)
- [playbooks_delegation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_delegation.html)
- [playbooks_vars_facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html)
- [playbooks_privilege_escalation](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_privilege_escalation.html)
- [vault](https://docs.ansible.com/ansible/latest/vault_guide/vault.html)
- [connection_details](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)
- [index](https://docs.ansible.com/ansible/latest/collections_guide/index.html)
- [playbooks_reuse](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse.html)
- [playbooks_loops](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_loops.html)
- [playbooks_tags](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_tags.html)
- [logging](https://docs.ansible.com/ansible/latest/reference_appendices/logging.html)
- [interpreter_discovery](https://docs.ansible.com/ansible/latest/reference_appendices/interpreter_discovery.html)

[Home](../README.md) · [Concepts](ansible.md) · [Scenarios and tricky](ansible-scenarios-and-tricky.md) · [Debug](../cheatsheets/ansible.md)
