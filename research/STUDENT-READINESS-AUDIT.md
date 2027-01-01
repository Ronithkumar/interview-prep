# Student readiness and discoverability audit

[Home](../README.md) · [Technical audit](TECHNICAL-AUDIT.md) · [Known limitations](KNOWN-LIMITATIONS.md)

Reviewed 2026-12-31. The handbook focuses exclusively on DevOps, cloud delivery and production operations. The goal is approachable explanations and practical judgement rather than an exhaustive list of unrelated technologies.

## Comparison with public DevOps learning projects

- [DevOps Exercises](https://github.com/bregman-arie/devops-exercises) provides a broad question bank. This handbook retains visible answers, a topic-first difficulty progression, candidate evidence distinctions and incident rollback/verification boundaries.
- [90DaysOfDevOps](https://github.com/MichaelCade/90DaysOfDevOps), [TrainWithShubham's challenge](https://github.com/TrainWithShubham/90DaysOfDevOps) and [roadmap.sh DevOps](https://roadmap.sh/devops) provide a sequenced learning experience. A [start-here guide](../learning/START-HERE.md) now makes the study order and proficiency checkpoints explicit.
- [Techiescamp DevOps projects](https://github.com/techiescamp/devops-projects) is project-oriented. A [local operations capstone and lab library](../learning/PRACTICE.md) now ties the individual chapter activities together without requiring a paid cloud environment.

This is an editorial comparison, not a ranking of projects or reuse of their question answers. For behavior and version-sensitive details, use the primary docs cited directly by the question.

## Changes for a student

- Start on a phone using concise visible answers. Choose foundational, time-limited interview or operations pathways.
- Use a glossary, safe lab plan, official beginner resource index and an acceptance checkpoint for every capstone phase.
- Read compact diagrams together with their text explanation. Mermaid is supported in [GitHub Markdown](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams); the new flowcharts use simple syntax. Rendering on GitHub and mobile devices remains to be checked.
- Use original opening-question anchors for quick warm-up and the chapter-level revision links for a broader curated shortlist. These links do not claim to cover every P0 question.

## Technical corrections

- TLS 1.3 references now cite [RFC 9846](https://datatracker.ietf.org/doc/html/rfc9846). Historical RFC 8446 remains identified as superseded.
- Kubernetes distinguishes the frozen Ingress API from the retired community ingress-nginx controller; [official retirement announcement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/).
- Added EndpointSlice caveats and local exercise acceptance/cleanup steps. Docker and Terraform examples distinguish live, local and synthetic validation.
- Original question titles, IDs and legacy anchors retained. A review script checks duplicate prompts, relative links and incident-card mapping.

## Verification boundaries

| Evidence | What it establishes |
| --- | --- |
| Documentation checks | Heading/anchor syntax, local link targets, question counts and scenario-card correspondence |
| Offline Python fixtures | Specified sample decision models, local files and isolated utilities; no real cloud service or workload validation |
| Official reference review | Selected mechanism/version checks; not independent engineer signoff |
| Proposed lab | Learning objective and acceptance criteria; an unexecuted exercise is not a passing test |

The complete local check set passed all 41 Python checker scripts and the separate Kubernetes fixture script in the review environment. Some checks require tools such as PyYAML, npm (offline only) or OpenSSL; see each script and its chapter. Docker, real Jenkins, cloud APIs, real Terraform and live Kubernetes operations were not exercised in this final review.

## Discoverability

Use a human-readable, descriptive README heading and distinct chapter headings, text navigation, meaningful link text and natural subject terms. [GitHub repository search](https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories) supports names, descriptions, topics and README content qualifiers. [Google SEO guidance](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) and [title link guidance](https://developers.google.com/search/docs/appearance/title-link) favor helpful content and descriptive titles, not repetitive keyword lists. Neither search visibility nor ranking can be guaranteed.

Owner-maintained metadata can help readers discover the project. [GitHub repository topics guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) explains their purpose. Repository settings and licensing decisions are separate from the handbook content.
