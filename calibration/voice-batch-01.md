# Voice calibration — Batch 01 (rewrite these in your own words)

Goal: capture YOUR natural writing voice so the system matches it instead of
guessing from one sample. For each passage, rewrite it the way you would
actually write it in a real assignment.

Rules:
- Keep every fact, number and name identical. You are only changing HOW it is said.
- Write it as you, naturally. Do NOT ask the agent for help, and do not
  polish for long — 5 to 10 minutes each, first natural version wins.
- Typos and grammar slips are fine: we measure structure and word choice,
  not spelling, and the system will not copy your errors.
- Write your version directly under each passage, after "YOUR REWRITE:".

When all six are done, tell the agent: "calibration batch 01 done". It will
compare every pair, update your voice profile, and show you which rules held
up across samples and which were one-off guesses.

---

## Passage 1 — Describing a setup (lab-report register)

The virtual machine was created with VirtualBox using the Ubuntu 22.04 image
from the course page. The disk was set to 20 GB and the network adapter was
left on NAT. After the first boot, the system was updated with the package
manager, which took about ten minutes. Python 3.10 was already installed, so
the only extra package needed was the testing framework. The project files
were copied into the working directory, and the test suite was run from
there. All 24 tests passed on the first run, so no code changes were needed
at that point.

YOUR REWRITE:

---

## Passage 2 — Reporting measured numbers (results register)

Three timing runs were recorded for each of the four sorting algorithms. For
an array of 100,000 integers, selection sort took 12.4 seconds, insertion
sort 4.1 seconds, merge sort 0.09 seconds, and the built-in sort 0.002
seconds. The gap grew when the input size doubled: selection sort took 49.8
seconds at 200,000 elements, which is almost exactly four times longer,
while merge sort took 0.21 seconds, a little over twice as long. The
built-in sort stayed under 0.005 seconds in every run.

YOUR REWRITE:

---

## Passage 3 — Explaining why (discussion register, with hedging)

The slow performance of selection sort at larger sizes matches what the
lecture predicted, since the number of comparisons grows with the square of
the input size. Merge sort's growth is close to the n log n line but
slightly above it, which is probably the overhead of copying arrays during
the merge step. The built-in sort's speed is hard to explain from the timing
data alone, because it uses a hybrid algorithm whose behaviour depends on
the structure of the input. A fairer comparison would run each algorithm on
sorted, reversed and random inputs separately.

YOUR REWRITE:

---

## Passage 4 — Arguing a point (essay register, with counterargument)

Requiring longer passwords does not automatically make accounts safer. A
12-character password that is a common phrase is weaker than a random
8-character one, because attackers try dictionary patterns before brute
force. The NIST guidelines from 2017 actually recommend this: minimum length
8, no forced complexity rules, and checking new passwords against lists of
known breached passwords. Forcing symbols and numbers mainly pushes users to
write passwords down or reuse them, which creates worse problems than the
rules solve.

YOUR REWRITE:

---

## Passage 5 — The deliberately robotic one (rewrite it until it sounds human)

In today's rapidly evolving digital landscape, the implementation of robust
security measures has become increasingly vital for organizations seeking to
safeguard their valuable assets. It is important to note that authentication
stands at the forefront of this critical endeavor, playing a pivotal role in
the broader framework of organizational resilience. Furthermore, the
multifaceted nature of modern threats underscores the necessity of
comprehensive solutions that leverage advanced technologies to deliver
seamless protection. By embracing a holistic approach, stakeholders can
unlock unprecedented levels of security while fostering a culture of trust
and accountability across the entire enterprise ecosystem.

YOUR REWRITE:

---

## Passage 6 — Opening a report (introduction register)

Cache memory sits between the CPU and main memory, and most of a program's
speed depends on how often it finds what it needs there. A cache hit costs
one or two cycles; a miss can cost hundreds. This report looks at how cache
behaviour changed when three loop-based programs were modified, using the
performance counters on the lab machine. Section 2 describes the programs,
Section 3 gives the measured counts, and Section 4 explains the two cases
where the changes made the programs slower instead of faster.

YOUR REWRITE:
