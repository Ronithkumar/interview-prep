# Study order

[Home](README.md)

## When the interview is close

1. Start with the [P0 questions](practice/quick-revision.md) for Linux and Bash. Explain process state, disk exhaustion, permissions, pipelines and exit codes without notes.
2. Trace a request from DNS to the application. Rehearse a timeout, a certificate failure and a failed deployment. Use the [incident finder](cheatsheets/INCIDENTS.md).
3. Rehearse Git recovery, Docker startup, Jenkins gating and a rollback. Draw the path from commit to running artifact.
4. Use the [AWS rounds](interview-questions/aws.md) to explain identity, network paths and target health. Then compare a failing Pod with a Terraform plan that would replace a resource.
5. Try the [mixed interview](practice/mock-interviews.md#round-12). Revisit only the questions where the changed assumption exposed a gap.

## For a longer preparation cycle

Rotate between a chapter, a lab and a spoken mock. Repeat missed questions after a day and again later in the week. Move a question to maintenance when you can explain it under a changed assumption and name a safe verification step.

## Expansion order

All 45 DevOps chapters now have full study files. Follow the [grouped study path](README.md#start-here): foundations, delivery and containers, AWS, infrastructure automation, then operations and reliability. The [coverage matrix](research/COVERAGE-MATRIX.md) identifies study areas. Remaining independent review and authorized disposable-environment tests are tracked in [progress](PROGRESS.md).
