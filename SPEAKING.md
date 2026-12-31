# How to give an answer an interviewer can follow

[Home](README.md) · [Incident checklist](cheatsheets/README.md)

[Four spoken STAR examples with lab evidence](practice/star.md)

## Pick the structure that fits the question

- **Concept · 30–45 seconds.** Lead with the answer in one sentence. Explain the mechanism. Give one consequence someone operating the system would care about. Stop before the follow-up.
- **Choice · 30–60 seconds.** State the constraint, compare the options, choose one and explain what would change your choice. For example, a shared branch changes the risk of rewriting history.
- **Unexpected output · 20–40 seconds.** Predict the result, identify the rule, then change one input to prove it. Say which shell or version you assume.
- **Hypothetical incident · 60–90 seconds.** Use STAR as a guide. Name the situation and task, walk through the action and explain the result you would verify. Give two possible causes and one check that separates them. Mention how you would back out. Keep extra commands for follow-ups.
- **Past incident · 60–90 seconds.** Use an event you actually worked on. Say what you owned, what evidence changed your mind and what happened. Use a measured result only if you can defend the measurement. Identify a lab as a lab.

## Worked example

**The API looks healthy but users see errors. What would you do?**

“I’d pick one failed request and check whether the gateway and application saw the same request ID. My first goal is to find where the failure starts while keeping the healthy instances available. If the gateway reports a connection failure and the application never sees the request, I’d compare its target port and listener with a healthy instance. If the application did receive it, I’d follow the dependency timings instead. I’d reverse a confirmed configuration regression on one target and repeat that request from the affected route. I’d expand only after user errors fall and latency stays stable.”

**If asked for personal experience**, replace the hypothetical with a true story. A useful opening is “I reproduced a similar failure in a lab. Here’s how I isolated it.” If you have no example, explain the plan honestly.

## Practise in three passes

1. Read only the question (cover the visible answer or stop scrolling) and record one uninterrupted answer.
2. Read the example and identify one missing mechanism or decision. Explain your reasoning without the page.
3. Ask a partner to change one fact. If your answer stays identical, revisit what the evidence actually tells you.

A strong answer makes a prediction, explains a trade-off and says how success is measured. Reading every command aloud usually buries the decision.
