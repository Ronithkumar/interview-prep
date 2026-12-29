# SadServers practice without spoilers

[Home](../README.md) · [Official lab catalogue](https://sadservers.com/scenarios) · [Incident finder](../troubleshooting/INCIDENTS.md)

Choose a challenge from the catalogue and work only inside its authorized environment. Record the success condition in your own words. Reproduce once, make a prediction, collect one discriminating observation and change only one variable. Keep the original test as the final check. These are original drills.

## A · The writer

A process can read yesterday’s log but cannot create today’s file. Free bytes look fine.

<details><summary>Hint 1</summary>

Creating a name checks a different object from reading an existing file. Ask which identity is writing.

</details>

<details><summary>Hint 2</summary>

Compare permission denied with no space left. Check the parent path, mount flags and inode count.

</details>

<details><summary>Reasoning and pass condition</summary>

For EACCES prove directory search and write rights, ACL and policy. For ENOSPC identify the exhausted storage dimension. For a read-only mount investigate why it changed before restoring writes. Pass when the service identity can create a test file and unintended users remain restricted. [Linux guide](../02-linux/06-debugging-cheatsheet.md)

</details>

## B · The endpoint

A local health check works. The grader reaches a different address and fails.

<details><summary>Hint 1</summary>

Write down both URLs, client locations and ports. Compare the exact failure phase.

</details>

<details><summary>Hint 2</summary>

Check the bound address and namespace. If a gateway exists, confirm its intended upstream.

</details>

<details><summary>Reasoning and pass condition</summary>

A loopback-only app might be correct behind a proxy. Decide which layer should accept remote connections. Restore only that boundary. Pass when the supplied test succeeds from the required path, with no unrelated exposure. [Network guide](../04-networking/06-debugging-cheatsheet.md)

</details>

## C · The false success

A scheduled job reports success but produces an empty report.

<details><summary>Hint 1</summary>

Separate the input reader, transformer and final writer. Which status reached the scheduler?

</details>

<details><summary>Hint 2</summary>

Compare interpreter, PATH, working directory, stage statuses and the difference between empty input and failed input.

</details>

<details><summary>Reasoning and pass condition</summary>

Use a tiny known fixture and a missing-input fixture. Verify a failed producer blocks publication and retains the prior valid report. Confirm the next scheduled execution. [Bash guide](../03-bash/06-debugging-cheatsheet.md)

</details>

## Debrief

Summarize the symptom, first wrong hypothesis, decisive observation, smallest safe change and proof of recovery in one minute. Record the hint level used. Retry later without hints.
