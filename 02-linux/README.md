# Linux

[Home](../README.md) · [How to answer](../SPEAKING.md)

Start with process state, permissions and storage. Then diagnose one failure using evidence from a workload and its host. Assume a GNU/Linux VM with procfs. The systemd and cgroup v2 examples require those facilities.

## Study

- [Basic](01-basic.md) · 9
- [Intermediate](02-intermediate.md) · 8
- [Advanced](03-advanced.md) · 5
- [Scenario-based](04-scenario-based.md) · 7
- [Tricky questions](05-tricky-questions.md) · 5

## Practise

- [Debugging cheatsheet](06-debugging-cheatsheet.md)
- [Quick revision](07-quick-revision.md)
- [Hands-on labs](08-hands-on-labs.md)
- [References](REFERENCES.md)

## Find an incident

- [The API is slow and load has doubled. Is CPU the cause?](06-debugging-cheatsheet.md#case-l401)
- [A worker exits with 137 while the host has free RAM. How do you prove an OOM kill?](06-debugging-cheatsheet.md#case-l402)
- [Writes fail after a large log was removed. Why is space still missing?](06-debugging-cheatsheet.md#case-l403)
- [There are free gigabytes but no new files can be created. What next?](06-debugging-cheatsheet.md#case-l404)
- [A service fails with permission denied after deployment. How do you isolate it?](06-debugging-cheatsheet.md#case-l405)
- [The host barely responds and many processes show D. What is safe to do?](06-debugging-cheatsheet.md#case-l406)
- [Why does an API stop accepting sockets with too many open files?](06-debugging-cheatsheet.md#case-l407)
