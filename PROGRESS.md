# Scope and progress

[Home](README.md)

Content baseline reviewed 2026-12-29. Reading-layout revision published and Git expansion reviewed 2026-12-31.

- [x] Initial remote inspection. GitHub showed an empty repository. The first commit created a README on main.
- [x] 33 expanded chapters. Linux has 140 primary prompts, Bash 145, Networking 165, Git 114, DevOps/SDLC 52, builds/artifacts 39, YAML/JSON 32, CI/CD 49, Jenkins 93, GitHub Actions 42, Docker 92, Kubernetes 101, AWS IAM 84, AWS VPC 66, AWS EC2, EBS, AMIs 83, AWS foundations 61, AWS S3 70, AWS load balancing, Auto Scaling 61, Terraform 74, AWS Route 53, CloudFront 69, Container internals 37, Helm 65, AWS ECR, ECS, EKS 67, AWS RDS, Aurora 69, Ansible 43, GitOps, Argo CD 39, Prometheus 41, AWS CloudWatch, CloudTrail 66, Grafana 31, AWS delivery services 65, Log aggregation 37, SRE 56 and DevSecOps 45. Their 2293 prompts include 517 incidents.
- [x] 12 focused rounds with five prompts each. These add 60 prompts including 12 incidents.
- [x] 34 production cheatsheets, a symptom index, three original SadServers-style drills, 107 core lab exercises and twelve mock rounds.
- [x] Technical source review, local documentation validation and selected isolated tests.
- [x] Reorganized the existing Linux, Bash, Networking and Git pages into a topic-first reading pattern without adding or dropping questions during that layout revision. Each topic has visible answers, stable old anchors and direct difficulty links.
- [ ] Promote focused rounds to full chapters with dedicated labs, expanded questions and independent review.
- [ ] Exercise cloud, orchestrator, service-manager and deployment procedures in authorized disposable environments.

## Expansion queue

Expand and migrate **one subject at a time**. Use topic-first learning order with difficulty levels inside topics. Each subject gets two study files in `interview-questions/` and one operational guide in `cheatsheets/`. The 33 expanded chapters use this layout; former focused-round concept filenames may be retained for stable links. Focused rounds stay in one file until their individual expansion. This is a work queue, not an automatic schedule.

1. [x] **Linux** · [85 concepts](interview-questions/linux-concepts.md) · [30 scenarios and 25 tricky questions](interview-questions/linux-scenarios-and-tricky.md) · [30 incident cards](cheatsheets/linux.md). All 34 prior IDs retained.
2. [x] **Bash** · [85 concepts](interview-questions/bash-concepts.md) · [30 scenarios and 30 tricky questions](interview-questions/bash-scenarios-and-tricky.md) · [30 incident cards](cheatsheets/bash.md). All 31 prior IDs retained. Eight labs and 49 new runnable examples.
3. [x] **Networking** · [100 concepts](interview-questions/networking-concepts.md) · [35 scenarios and 30 tricky questions](interview-questions/networking-scenarios-and-tricky.md) · [35 incident cards](cheatsheets/networking.md). All 34 earlier IDs retained. Nine labs and 35 local checks.
4. [x] **Git and GitHub** · [69 concepts](interview-questions/git-concepts.md) · [24 scenarios and 21 tricky questions](interview-questions/git-scenarios-and-tricky.md) · [24 incident cards](cheatsheets/git.md). All 32 prior IDs retained. Eight labs; 18 isolated checks.
5. [x] **DevOps and SDLC** · [33 concepts](interview-questions/devops-fundamentals.md) · [11 scenarios and eight tricky questions](interview-questions/devops-fundamentals-scenarios-and-tricky.md) · [11 incident cards](cheatsheets/devops-fundamentals.md). All five earlier prompts retained. Three labs and a tested synthetic metrics fixture.
6. [x] **Builds and artifacts** · [24 concepts](interview-questions/build-tools.md) · [Nine scenarios and six tricky questions](interview-questions/build-tools-scenarios-and-tricky.md) · [Nine incident cards](cheatsheets/build-tools.md). Five earlier prompts retained; three labs, two locally exercised with fixtures.
7. [x] **YAML and JSON** · [20 concepts](interview-questions/build-tools-configuration.md) · [Seven scenarios and five tricky questions](interview-questions/build-tools-configuration-scenarios-and-tricky.md) · [Seven incident cards](cheatsheets/build-tools-configuration.md). Five earlier prompts retained; three local parser/schema labs.
8. [x] **CI/CD** · [29 concepts](interview-questions/cicd.md) · [Twelve scenarios and eight tricky questions](interview-questions/cicd-scenarios-and-tricky.md) · [Twelve incident cards](cheatsheets/cicd.md). Five earlier prompts retained; three local synthetic labs plus one tabletop.
9. [x] **Jenkins** · [52 concepts](interview-questions/jenkins.md) · [22 scenarios and 19 tricky questions](interview-questions/jenkins-scenarios-and-tricky.md) · [22 incident cards](cheatsheets/jenkins.md). Five earlier prompts retained; 3 labs.
10. [x] **GitHub Actions** · [25 concepts](interview-questions/github-actions.md) · [10 scenarios and 7 tricky questions](interview-questions/github-actions-scenarios-and-tricky.md) · [10 incident cards](cheatsheets/github-actions.md). Five earlier prompts retained; 3 labs.
11. [x] **Docker** · [53 concepts](interview-questions/docker.md) · [20 scenarios and 19 tricky questions](interview-questions/docker-scenarios-and-tricky.md) · [20 incident cards](cheatsheets/docker.md). Five earlier prompts retained; 3 labs.
12. [x] **Kubernetes** · [57 concepts](interview-questions/kubernetes.md) · [23 scenarios and 21 tricky questions](interview-questions/kubernetes-scenarios-and-tricky.md) · [23 incident cards](cheatsheets/kubernetes.md). Five earlier prompts retained; 3 labs.
13. [x] **AWS IAM** · [46 concepts](interview-questions/aws-iam.md) · [18 scenarios and 20 tricky questions](interview-questions/aws-iam-scenarios-and-tricky.md) · [18 incident cards](cheatsheets/aws-iam.md). Five earlier prompts retained; 2 labs.
14. [x] **AWS VPC** · [35 concepts](interview-questions/aws-vpc.md) · [17 scenarios and 14 tricky questions](interview-questions/aws-vpc-scenarios-and-tricky.md) · [17 incident cards](cheatsheets/aws-vpc.md). Five earlier prompts retained; 3 labs.
15. [x] **AWS EC2, EBS and AMIs** · [46 concepts](interview-questions/aws-ec2.md) · [19 scenarios and 18 tricky questions](interview-questions/aws-ec2-scenarios-and-tricky.md) · [19 incident cards](cheatsheets/aws-ec2.md). Five earlier prompts retained; 3 labs.
16. [x] **AWS foundations** · [35 concepts](interview-questions/aws-foundations.md) · [12 scenarios and 14 tricky questions](interview-questions/aws-foundations-scenarios-and-tricky.md) · [12 incident cards](cheatsheets/aws-foundations.md). Five earlier prompts retained; 1 labs.
17. [x] **AWS S3** · [37 concepts](interview-questions/aws-s3.md) · [18 scenarios and 15 tricky questions](interview-questions/aws-s3-scenarios-and-tricky.md) · [18 incident cards](cheatsheets/aws-s3.md). Five earlier prompts retained; 3 labs.
18. [x] **AWS load balancing and Auto Scaling** · [32 concepts](interview-questions/aws-load-balancing.md) · [15 scenarios and 14 tricky questions](interview-questions/aws-load-balancing-scenarios-and-tricky.md) · [15 incident cards](cheatsheets/aws-load-balancing.md). Five earlier prompts retained; 3 labs.
19. [x] **Terraform** · [42 concepts](interview-questions/terraform.md) · [15 scenarios and 17 tricky questions](interview-questions/terraform-scenarios-and-tricky.md) · [15 incident cards](cheatsheets/terraform.md). Five earlier prompts retained; 1 labs.
20. [x] **AWS Route 53 and CloudFront** · [36 concepts](interview-questions/aws-dns-cdn.md) · [18 scenarios and 15 tricky questions](interview-questions/aws-dns-cdn-scenarios-and-tricky.md) · [18 incident cards](cheatsheets/aws-dns-cdn.md). Five earlier prompts retained; 3 labs.
21. [x] **Container internals** · [23 concepts](interview-questions/docker-internals.md) · [8 scenarios and 6 tricky questions](interview-questions/docker-internals-scenarios-and-tricky.md) · [8 incident cards](cheatsheets/docker-internals.md). Five earlier prompts retained; 2 labs.
22. [x] **Helm** · [38 concepts](interview-questions/helm.md) · [13 scenarios and 14 tricky questions](interview-questions/helm-scenarios-and-tricky.md) · [13 incident cards](cheatsheets/helm.md). Five earlier prompts retained; 1 labs.
23. [x] **AWS ECR, ECS and EKS** · [36 concepts](interview-questions/aws-containers.md) · [17 scenarios and 14 tricky questions](interview-questions/aws-containers-scenarios-and-tricky.md) · [17 incident cards](cheatsheets/aws-containers.md). Five earlier prompts retained; 3 labs.
24. [x] **AWS RDS and Aurora** · [36 concepts](interview-questions/aws-rds.md) · [18 scenarios and 15 tricky questions](interview-questions/aws-rds-scenarios-and-tricky.md) · [18 incident cards](cheatsheets/aws-rds.md). Five earlier prompts retained; 3 labs.
25. [x] **Ansible** · [27 concepts](interview-questions/ansible.md) · [9 scenarios and 7 tricky questions](interview-questions/ansible-scenarios-and-tricky.md) · [9 incident cards](cheatsheets/ansible.md). Five earlier prompts retained; 2 labs.
26. [x] **GitOps and Argo CD** · [25 concepts](interview-questions/gitops.md) · [8 scenarios and 6 tricky questions](interview-questions/gitops-scenarios-and-tricky.md) · [8 incident cards](cheatsheets/gitops.md). Five earlier prompts retained; 2 labs.
27. [x] **Prometheus** · [26 concepts](interview-questions/prometheus.md) · [9 scenarios and 6 tricky questions](interview-questions/prometheus-scenarios-and-tricky.md) · [9 incident cards](cheatsheets/prometheus.md). Five earlier prompts retained; 2 labs.
28. [x] **AWS CloudWatch and CloudTrail** · [35 concepts](interview-questions/aws-observability.md) · [17 scenarios and 14 tricky questions](interview-questions/aws-observability-scenarios-and-tricky.md) · [17 incident cards](cheatsheets/aws-observability.md). Five earlier prompts retained; 4 labs.
29. [x] **Grafana** · [19 concepts](interview-questions/grafana.md) · [7 scenarios and 5 tricky questions](interview-questions/grafana-scenarios-and-tricky.md) · [7 incident cards](cheatsheets/grafana.md). Five earlier prompts retained; 2 labs.
30. [x] **AWS delivery services** · [34 concepts](interview-questions/aws-delivery.md) · [17 scenarios and 14 tricky questions](interview-questions/aws-delivery-scenarios-and-tricky.md) · [17 incident cards](cheatsheets/aws-delivery.md). Five earlier prompts retained; 4 labs.
31. [x] **Log aggregation** · [23 concepts](interview-questions/logging.md) · [8 scenarios and 6 tricky questions](interview-questions/logging-scenarios-and-tricky.md) · [8 incident cards](cheatsheets/logging.md). Five earlier prompts retained; 2 labs.
32. [x] **SRE** · [32 concepts](interview-questions/sre.md) · [12 scenarios and 12 tricky questions](interview-questions/sre-scenarios-and-tricky.md) · [12 incident cards](cheatsheets/sre.md). Five earlier prompts retained; 4 labs.
33. [x] **DevSecOps** · [28 concepts](interview-questions/devsecops.md) · [9 scenarios and 8 tricky questions](interview-questions/devsecops-scenarios-and-tricky.md) · [9 incident cards](cheatsheets/devsecops.md). Five earlier prompts retained; 1 labs.
34. [ ] Continue through the [remaining 12 rounds](research/COVERAGE-MATRIX.md) individually, prioritizing core delivery and cloud topics. Track remaining coverage and lab validation.

For each subject retain IDs, audit overlap, verify technical citations, exercise safe examples and publish a reviewed revision before advancing.

**Counting rule.** The 2353 primary prompts include 529 incident questions. Follow-ups attached to expanded answers, mock prompts, revision links and repeated runbook text do not increase that count. A focused round includes short spoken follow-ups that build on its opening answer.

[Coverage and gaps](research/COVERAGE-MATRIX.md) · [Audit](research/TECHNICAL-AUDIT.md)
