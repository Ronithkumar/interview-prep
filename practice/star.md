# Four short STAR answers you can practise

[Home](../README.md) · [Mock rounds](mock-interviews.md) · [Speaking strategy](../SPEAKING.md)

These are model answers based on reproducible lab observations. Practise the lab before using the first person. Say it was a lab. If you have a real incident, substitute only evidence and decisions you can defend.

## Linux · Why did the data survive deletion?

**Interviewer** — Tell me about a time a filesystem behaved differently from what you expected.

**45-second answer**

“In a local filesystem lab, I wanted to understand why deleting a log might leave storage occupied. I created a small file with two names and kept a reader open. I checked that both names pointed to the same inode, removed the names and checked the file through the reader. The link count fell to zero, yet the reader could still read the original content. That showed me why a directory scan can miss an unlinked file. In production I’d identify the owning process and its log-reopen procedure before proposing a restart.”

**If challenged** — The lab demonstrated inode lifetime. It did not measure production disk recovery or prove every df and du difference has this cause.

[Reproduce the lab](../interview-questions/linux-scenarios-and-tricky.md#labs) · [Apply it to an incident](../interview-questions/linux-scenarios-and-tricky.md#l403)

## Bash · How did a failure look successful?

**Interviewer** — Describe a debugging experiment that changed how you’d design a pipeline.

**40-second answer**

“I wanted to check whether a logging stage could hide a failed build. I replaced the build with a harmless command that always fails and piped it into a successful reader. With default Bash behavior the pipeline reported zero. I changed just one setting, pipefail, and the same pipeline reported one. That isolated the status handling without touching a real deployment. For a production gate I’d capture both stage statuses and add a negative test that proves a failed build cannot promote an artifact.”

**If challenged** — The test demonstrated shell behavior. CI wrappers can still override the result, so I’d test the complete gate separately.

[Reproduce the lab](../interview-questions/bash-scenarios-and-tricky.md#labs) · [Diagnose a pipeline](../interview-questions/bash-scenarios-and-tricky.md#b402)

## Networking · What exactly did the health check prove?

**Interviewer** — Give me an example of a check that could give false confidence.

**40-second answer**

“In a loopback lab I compared two routes on the same test server. One returned HTTP 200 and the other returned 503. I wanted to see whether checking the curl process alone would distinguish them. I recorded the process exit status and HTTP response code separately. Both transfers exited zero, even though one route was unavailable. I’d use that result to design a readiness gate that checks the expected HTTP code and, where useful, the response content. I’d also test it from the caller’s network.”

**If challenged** — The fixture used local HTTP. It says nothing about external DNS, certificate validation or VPC routing.

[Reproduce the lab](../interview-questions/networking-scenarios-and-tricky.md#labs) · [Explain curl status](../interview-questions/networking-scenarios-and-tricky.md#n501)

## Git · How did you protect both sides of a conflict?

**Interviewer** — How do you avoid losing a teammate’s change during a merge?

**45-second answer**

“In a disposable repository I started with one shared setting and changed it differently on two branches. Before merging I checked that each branch had one unique commit. During the conflict, Git marked the file UU. I inspected the index stages and confirmed that one side contained red and the other green. Because the exercise had no agreed final value, I aborted the merge and verified the original branch still contained red. In a real release I’d agree on the intended setting, validate the combined configuration and only then continue.”

**If challenged** — This was an ordinary merge started from a clean tree. During a rebase the interpretation of the two sides changes.

[Reproduce the lab](../interview-questions/git-scenarios-and-tricky.md#labs) · [Review the conflict runbook](../interview-questions/git-scenarios-and-tricky.md#g401)

## Turn one of your own examples into STAR

1. **Situation · 5–10 seconds.** What failed, who noticed and where did it happen?
2. **Task · 5 seconds.** What were you personally responsible for? What constraint mattered?
3. **Action · 20–35 seconds.** What did you compare, what did you learn and why did you choose that action?
4. **Result · 10–15 seconds.** What observation showed improvement? What remained uncertain? What check would prevent a repeat?

If you lack a measured result, use an observable one. “The same request passed on the repaired version and still failed on the control” is more useful than an invented percentage.
