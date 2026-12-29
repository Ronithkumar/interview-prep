# DevOps interview prep and troubleshooting

Use this handbook to practise explaining systems and diagnosing incidents. Examples assume a GNU/Linux host, Bash and an authorized environment. Redact logs, paths and customer data before sharing.

## Start an investigation

1. **Scope the impact.** Record the first failing request, time zone, affected users, environment and last known good release.
2. **Choose a comparison.** Compare a failing host or request with a healthy one under similar load.
3. **Find the first failing boundary.** Check the client, name resolution, transport, service and dependencies in order. Stop when evidence contradicts your hypothesis.
4. **Decide how to recover.** Preserve evidence. Choose the smallest reversible action with an owner and a rollback condition.
5. **Prove recovery.** Repeat the failing request from the affected location. Check errors, latency and backlog over a representative window.

## Interview practice

Start with Linux, Bash, Networking and Git. Explain one mechanism, give a concrete example and name the observation that would change your mind. For incidents, state the impact and your first safe check before proposing a change.

P0 covers essential skills. P1 covers day-to-day depth. P2 covers specialised cases. Priority reflects learning value and operational risk. It does not estimate interview frequency.
