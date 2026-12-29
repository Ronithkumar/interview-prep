# Linux · Hands-on labs

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)

## A · Why did the log vanish?

Use a fresh directory in a disposable VM. **P** Create a tiny sample, give it two hard links and keep an open reader. Predict the inode and link count after each name is removed. Remove only your lab names. Close the reader last.

**Pass** if you can show the same device and inode, explain the surviving open descriptor and describe why a real disk may show no visible size change for a tiny file.

<details><summary>Hint</summary>

Compare `stat` with the reader’s `/proc/PID/fd` view. You do not need a full disk.

</details>

## B · Permission boundary

**P** Draw a path with a 0750 parent and 0644 file. Compare the owner, a group member and an unrelated service identity. Assume no ACL or special privileges. Repeat with a 0711 parent.

**Pass** if you distinguish listing from lookup and identify which identity can open a known filename in each case.

<details><summary>Check</summary>

With 0750 the unrelated identity cannot traverse the parent. With 0711 it can search for a known name but cannot list the directory.

</details>

## C · Timed triage

Use the sample in the cheatsheet. Within two minutes explain what you can infer, one rival cause and one observation that would distinguish local storage from a remote mount. Do not induce load.

**Pass** if you compare mount type, pressure and device evidence before suggesting any repair.

---

[Home](../README.md) · [Linux](README.md) · [Answer strategy](../SPEAKING.md) · [Risk labels](../troubleshooting/README.md#risk-labels)

[← Quick revision](07-quick-revision.md) · [References →](REFERENCES.md)
