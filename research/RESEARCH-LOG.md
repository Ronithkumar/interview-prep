# Research log

[Home](../README.md)

## 2026-12-29

1. Inspected the public GitHub repository and authenticated repository metadata before initialization. Both indicated an empty repository. The default branch was main. There were no existing files to reconcile.
2. Searched public DevOps and SRE accounts by role and topic. Read four LeetCode role reports plus an operations report, a GeeksforGeeks campus report and a public Glassdoor report. Compared overlapping versions of the same posts by URL and context. Two Reddit search excerpts inform context only. AmbitionBox was unavailable under robots.txt.
3. Compared reported themes with a GitHub practice repository, the SadServers catalogue and Google SRE troubleshooting guidance. Used the reports to prioritize coverage. No frequency model or employer endorsement is implied.
4. Looked up matching behaviors or terms within manuals, standards and vendor pages. The technical references identify the relevant source, with section cues for the expanded chapters. Some GNU Bash HTML pages were inaccessible. Used the Bash manual distributed through man7, local Bash behavior and ShellCheck explanations for specific pitfalls.
5. Authored independent examples, tested selected outputs, reviewed rollback boundaries and checked the Markdown graph. No cloud resource changes were performed.

## Bash expansion · 2026-12-29

Reviewed seven additional public sources across LeetCode, GeeksforGeeks and Glassdoor. [E22 to E28](INTERVIEW-EXPERIENCES.md#e22) separate first-person accounts, format-only mentions and an aggregate listing. The exercises are original. These sources cannot establish interview frequency.

- [Fortinet report](INTERVIEW-EXPERIENCES.md#e22) and [process filter listing](INTERVIEW-EXPERIENCES.md#e26) → [host-health report](../interview-questions/bash-concepts.md#b227). The practice data and threshold were chosen for the exercise.
- [Amazon report](INTERVIEW-EXPERIENCES.md#e23) → [literal search](../interview-questions/bash-concepts.md#b125) and [option-like inputs](../interview-questions/bash-scenarios-and-tricky.md#b412).
- [Ascendeum listing](INTERVIEW-EXPERIENCES.md#e24) → [measurement units](../interview-questions/bash-concepts.md#b127) and [file ranking](../interview-questions/bash-concepts.md#b229).
- [Qualys](INTERVIEW-EXPERIENCES.md#e25) and [Zoho](INTERVIEW-EXPERIENCES.md#e27) informed the timed [labs](../interview-questions/bash-scenarios-and-tricky.md#labs). [Q2](INTERVIEW-EXPERIENCES.md#e28) mentions Bash as a subject.

Checked the Bash manual distributed through man7 and Debian, relevant Linux utility manuals, ShellCheck project guidance, Bats, curl, jq, OpenSSH, Jenkins, GitHub and HTTP documentation. The GNU Bash HTML pages tried in this pass and the AmbitionBox interview page could not be retrieved. No gated material or unverified question attribution was used. [Documentation index](../interview-questions/bash-concepts.md#references).

## Linux expansion · 2026-12-29

Reviewed nine additional public accounts [E13 to E21](INTERVIEW-EXPERIENCES.md#e13) across four LeetCode posts, three GeeksforGeeks reports and two Glassdoor pages. Deduplicated by account and URL. Used themes to choose prompts, then checked behavior against upstream and distribution documentation. These are separate forms of evidence. The examples are original.

- [E13](INTERVIEW-EXPERIENCES.md#e13) → [fleet kernel rollout](../interview-questions/linux-concepts.md#l324).
- [E15](INTERVIEW-EXPERIENCES.md#e15) → [PID 1](../interview-questions/linux-concepts.md#l209) and [file transfer](../interview-questions/linux-concepts.md#l229).
- [E19](INTERVIEW-EXPERIENCES.md#e19) → distinguish [inode exhaustion](../interview-questions/linux-scenarios-and-tricky.md#l404), [quota](../interview-questions/linux-scenarios-and-tricky.md#l420) and [file attributes](../interview-questions/linux-scenarios-and-tricky.md#l421). These are practice branches, not an asserted employer answer key.
- [E21](INTERVIEW-EXPERIENCES.md#e21) → [inode identity](../interview-questions/linux-concepts.md#l112) and [CPU by thread](../interview-questions/linux-concepts.md#l214).

Reviewed Linux manual pages, procfs, cgroup v2 and memory documentation, systemd manuals, OpenSSH, Debian, Ubuntu, GNU binutils and Microsoft WSL guidance. [Reference index](../interview-questions/linux-concepts.md#references). Version-sensitive behavior must be checked against the actual machine.

## Trace examples

- [E5](INTERVIEW-EXPERIENCES.md#e5) motivated [background jobs](../interview-questions/bash-concepts.md#b106), [subnet reasoning](../interview-questions/networking-concepts.md#n104) and [large-log aggregation](../interview-questions/bash-concepts.md#b304).
- [E8](INTERVIEW-EXPERIENCES.md#e8) informed [service health](../interview-questions/linux-concepts.md#l106) and [filesystem capacity](../interview-questions/linux-concepts.md#l105).
- [E1](INTERVIEW-EXPERIENCES.md#e1) describes Git topics. [Merge versus rebase](../interview-questions/git-concepts.md#g201) is an independently composed follow-up.
- [E2](INTERVIEW-EXPERIENCES.md#e2) describes Bash output reasoning. The [false green build](../interview-questions/bash-scenarios-and-tricky.md#b402) is a new practice scenario.

## Research limits

The reviewed accounts are a convenience sample across roles and years. Public access varies. A topic absent from the sample can still be operationally important. When a source or product changes, record the revised version and repeat the relevant checks.
