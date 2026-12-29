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

The [expansion queue](PROGRESS.md#expansion-queue) proceeds from Linux to Bash, Networking and Git, one revision at a time. Delivery, Docker, AWS, Kubernetes and Terraform follow. Add controlled monitoring, security and recovery labs after the core services are reproducible. Consult the [matrix](research/COVERAGE-MATRIX.md) to see which topics have shorter rounds.
