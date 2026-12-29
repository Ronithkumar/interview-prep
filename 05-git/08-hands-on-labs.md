# Git and GitHub · Hands-on labs

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)

## A · Controlled conflict

In a **new disposable repository** make a baseline file containing blue. Branch from it. Change the same line to green on the feature and red on main, committing each. Start a normal merge of the feature into main.

**Pass** if you predict the left-right counts, explain the index stages and recover the clean pre-merge state. These are local **C** operations in a lab only.

<details><summary>Check</summary>

Before integration the unique counts are 1 and 1. The conflict is UU. Stages 1, 2 and 3 contain blue, red and green respectively. A merge abort from this clean baseline restores red.

</details>

## B · Rescue a detached change

Use a separate disposable checkout. Check out a commit without a branch and create a harmless draft commit. Give it a new branch name before leaving. Switch to main and inspect the draft through the branch.

**Pass** if you can recover the exact draft content without moving main. Explain what the local reflog could do if you had forgotten to name the commit.

## C · Undo without hiding history

On a clean disposable branch create one ordinary change. Record the previous file content. Revert that single change.

**Pass** if the file matches its previous state, the original change and its inverse both remain in history, and you can explain why a database migration would need separate treatment.

---

[Home](../README.md) · [Git and GitHub](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)
