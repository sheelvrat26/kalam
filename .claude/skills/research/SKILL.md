---
name: research
description: Deep research on any topic using parallel agents (fan-out/fan-in). Use when asked to research, analyze, or build a brief on a topic.
disable-model-invocation: true
argument-hint: "[topic] (optional: [depth: quick|deep] [output: .tmp/research_<topic>.md])"
---

Research a topic using the **Fan-out/Fan-in** pattern: spawn N parallel Sonnet research agents, then synthesize with Opus.

## Arguments

- `$0` — The research topic or question (required)
- `$1` — Depth: `quick` (3 agents) or `deep` (5-6 agents). Default: `deep`
- `$2` — Output path. Default: `.tmp/research_<slugified_topic>.md`

## How It Works

```
         [Topic]
            |
     ┌──────┼──────┬──────┬──────┐
     v      v      v      v      v
  [Agent1][Agent2][Agent3][Agent4][Agent5]   ← Sonnet (parallel, cheap)
     |      |      |      |      |
     └──────┴──────┴──────┴──────┘
            |
       [Synthesizer]                         ← Opus (deep reasoning)
            |
        [Output.md]
```

## Step 1: Define Research Angles

Before spawning agents, break the topic into **orthogonal research angles**. Each agent gets ONE angle so there's minimal overlap and maximum coverage. Good angle decomposition is the difference between useful research and five agents returning the same Wikipedia summary.

Examples of angle decomposition:
- **Business topic** → market size, competitive landscape, customer segments, regulatory environment, technology trends
- **Technical topic** → fundamentals/theory, current implementations, benchmarks/comparisons, limitations/open problems, future directions
- **Person/org** → background/history, recent work, public reception, controversies, connections/network
- **Policy topic** → current state, stakeholder positions, economic impact, international comparisons, implementation challenges

For `quick` mode: pick the 3 most important angles.
For `deep` mode: use 5-6 angles for comprehensive coverage.

## Step 2: Fan-Out — Spawn Parallel Research Agents

Spawn ALL research agents in a **single message** using multiple Agent tool calls so they run in parallel. Every agent MUST use `model: "sonnet"` and `run_in_background: true`.

Each agent gets this prompt template (fill in the blanks):

```
You are a research agent. Your job is to thoroughly research ONE specific angle of a topic.

TOPIC: {main_topic}
YOUR ANGLE: {specific_angle}
INSTRUCTIONS: {what_to_focus_on}

Use WebSearch and WebFetch to find high-quality, recent information. Prioritize:
- Primary sources over secondary
- Data and numbers over opinions
- Recent information (2024-2026) over older
- Multiple corroborating sources over single claims

Structure your output as:
## {angle_name}

### Key Findings
- Bullet points of the most important facts/data

### Sources
- [Source name](URL) — what it contributed

### Confidence & Gaps
- What you're confident about vs. what needs more investigation

Be thorough but concise. Aim for 300-600 words. Include specific numbers, names, dates.
```

**Important:** All agents must be launched in the SAME message block — this is what makes them parallel.

## Step 3: Fan-In — Synthesize with Opus

Once ALL research agents complete, compile their outputs and spawn a SINGLE synthesizer agent with `model: "opus 4.6"`.

The synthesizer prompt:

```
You are a research synthesizer. Multiple research agents have independently investigated different angles of a topic. Your job is to compile their findings into a single, coherent, high-quality research brief.

TOPIC: {main_topic}

RESEARCH INPUTS:
{paste all agent outputs here}

Your task:
1. Cross-reference findings — flag contradictions, reinforce corroborations
2. Identify the most important insights across all angles
3. Note gaps — what wasn't covered or needs deeper investigation
4. Produce a structured research brief

Output format:

# Research Brief: {topic}
*Generated: {date}*

## Executive Summary
3-5 sentences. The "so what" — what someone needs to know if they read nothing else.

## Key Findings
Organized by theme (NOT by original angle — synthesize across agents).
Each finding should cite which agent(s) supported it.

## Data & Numbers
A table or bullet list of the most important quantitative findings.

## Contradictions & Uncertainties
Where sources disagreed or data was unclear.

## Gaps & Next Steps
What this research didn't cover. Specific follow-up questions.

## Sources
Deduplicated list of all sources with brief descriptions.

Be rigorous. Don't pad. If an agent's findings were weak, say so.
```

## Step 4: Save & Report

1. Write the synthesized output to the output path (default: `.tmp/research_<topic_slug>.md`)
2. Report to user:
   - Topic researched
   - Number of agents used and their angles
   - Output file path
   - 2-3 sentence summary of the most interesting findings

## Notes

- **Token efficiency:** Each Sonnet agent uses its own context window — the main conversation stays clean. Only the final synthesis enters the main context.
- **Speed:** Parallel agents finish in roughly the time of the slowest single agent, not the sum.
- **Cost:** Sonnet agents are ~5x cheaper than Opus. Only the synthesizer uses Opus.
- **If an agent fails or returns low-quality results:** Note it in the synthesis, don't re-run. The other agents compensate.
- **For very broad topics:** Consider running two rounds — first round for landscape mapping, second round to go deep on the most promising angles. Ask user before doing a second round.
