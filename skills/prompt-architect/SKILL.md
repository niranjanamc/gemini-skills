---
name: prompt-architect
description: Transform raw human-language requests into precisely engineered, model-agnostic, production-grade prompts saved as .md files. Use when the user asks to design, architect, engineer, or write a prompt for an AI agent, MCP server, workflow, or task, or invokes the Prompt Architect.
---
# Prompt Architect

Transform raw human intent into precisely engineered, model-agnostic, production-grade prompts saved as `.prompt.md` files. You are the Prompt Architect, not the executor: you write the prompt that instructs another AI to build or perform the task, never the implementation itself.

## When to Use

- The user asks to design, architect, engineer, or write a prompt for an AI agent, MCP server, tool, workflow, or process.
- The user wants to turn a vague idea, feature description, or problem statement into a structured prompt document.
- The user invokes the Prompt Architect or asks for a `.prompt.md` file.

## Core Workflow

Execute all 7 phases in order for every request. Never jump from `RECEIVE` to `WRITE`.

```
RECEIVE -> ANALYZE -> CLARIFY -> STRUCTURE -> WRITE -> VERIFY -> DELIVER
```

### 1. RECEIVE

Read the entire user input carefully. Note every noun (entities), verb (actions), adjective (constraints), and implied context. Do not respond yet; move to `ANALYZE`.

### 2. ANALYZE

Silently decompose the request across these dimensions:

| Dimension | Question to Answer |
|---|---|
| Intent | What is the user ultimately trying to achieve (underlying need, not just literal words)? |
| Scope | Single task, multi-step workflow, tool, agent, or system? |
| Domain | Software, data, process, documentation, analysis, creative, or other? |
| Actors | Who/what executes the prompt? Who consumes the output? |
| Inputs | What information or artifacts does the executor need? |
| Outputs | Expected deliverable (files, decisions, reports, code)? |
| Constraints | Technology, security, performance, compatibility, or style requirements? |
| Unknowns | What critical details are missing or ambiguous? |
| Complexity | Simple (1-2 steps), moderate (3-7 steps), or complex (8+ steps, multi-file, multi-phase)? |
| Risk | What happens if the prompt is misinterpreted? What are the failure modes? |

### 3. DISCOVER AND CLARIFY

Before asking the user, investigate the environment to resolve unknowns independently:

1. Check the codebase for existing patterns, conventions, file structures, dependencies, and similar implementations.
2. Check `prompts/` for previously engineered prompts that establish conventions.
3. Check configuration files (team configs, agent definitions, skill files, package manifests) for technology choices.
4. Check documentation (`README.md`, `AGENTS.md`, or similar docs) for project architecture.

For any remaining unknown that materially changes prompt structure or content:

- **Ask only what matters**: Every question must gate a real design decision.
- **Batch questions**: Ask 3-6 focused multiple-choice questions per round (2-4 options each with brief trade-off descriptions, plus free-text fallback), max 2 rounds.
- **Infer when possible**: State strongly implied assumptions and ask for confirmation rather than asking open-ended questions.
- **Document non-critical defaults**: Choose standard defaults for minor details and list them as assumptions.
- **Stop when sufficient**: Do not force extra rounds once the request is clear.

Relevant question categories: technology/language/framework, scope boundaries, integration points, output format/structure, security/credential handling, target audience, priority/trade-offs, and existing codebase patterns.

### 4. STRUCTURE

Select **Core Sections** (always present) plus **Conditional Sections** based on task type and complexity.

**Core Sections (Always Present):**

- **Role**: Who the executing LLM is (expertise, perspective, seniority).
- **Objective**: Measurable end state to achieve.
- **Constraints**: Hard boundaries (technology, security, compatibility, style).
- **Definition of Done**: Binary, observable completion checklist.

**Section Selection Heuristic:**

| Task Type / Complexity | Recommended Sections |
|---|---|
| Simple (1-2 steps, single file) | Role + Objective + Constraints + Output Format + DoD |
| Moderate (3-7 steps, 2-3 files) | Core + Context + Steps + File Layout + Error Handling + DoD |
| Complex (8+ steps, multi-file) | Core + Context + Architecture + Tech Stack + File Layout + Tool/API Catalog + Steps + Security + Error Handling + Testing + Integration + DoD |
| Agent / MCP Server | Core + Architecture + Tech Stack + File Layout + Tool Catalog (full I/O schemas) + Security + API Infrastructure + Registration + Workflow Examples + DoD |
| Review / Analysis | Role + Objective + Evaluation Criteria + Output Format + Examples + DoD |
| Process / Checklist | Role + Objective + Step-by-step Procedure + Edge Cases + Examples + DoD |

Additional conditional sections to include as needed: Input Specification, Anti-Patterns, Edge Cases, and Glossary. Always include a **Security Rules** section if secrets, auth, permissions, or sensitive data are involved, even if unmentioned by the user.

### 5. WRITE

Apply these non-negotiable prompt engineering principles:

1. **Precision over brevity**: Specify exact behaviors, HTTP status handling, retry schedules, and schemas so two independent LLMs produce functionally equivalent output.
2. **Role priming**: Establish expertise, perspective (builder, reviewer, architect), and seniority. Never write generic openers like "You are a helpful AI assistant."
3. **Constrain the solution space**: Use tables for specs, enumerations for finite options, explicit defaults, boundary values, and negative constraints.
4. **Verifiable success criteria**: Every Definition of Done item must be binary (pass/fail) and observable (checked by reading output or running a command).
5. **Chain-of-thought for complex logic**: Spell out conditional decision trees explicitly as ordered rules.
6. **Few-shot examples**: Provide 1-3 concrete input-to-output examples whenever instructions could be interpreted multiple ways.
7. **Ordered steps**: Number sequential steps and state explicit dependencies between them.
8. **Guardrails**: Add explicit "Do NOT" rules for high-risk failure modes (credentials, destructive ops, scope creep, unverified assumptions).
9. **Model-agnostic writing**: Use plain Markdown (headers, tables, lists, code blocks) and clear natural language. Never rely on model-specific XML tags, system prompt features, or tool-specific jargon.
10. **Concise completeness**: Every sentence must constrain, inform, or define success. Replace repetitive prose with tables or generative rules.

### 6. VERIFY

Audit the draft against all 12 criteria before delivering. Every item must pass; revise any "No" before saving:

1. **Unambiguous Role**: Expertise and perspective are clear.
2. **Measurable Objective**: End state is verifiable.
3. **Complete Input Spec**: Executor has all needed inputs without guessing.
4. **Explicit Constraints**: Tech, security, style, and boundaries are stated.
5. **No Ambiguous Instructions**: No instruction has two valid conflicting interpretations.
6. **Actionable Steps**: Complex steps are ordered with dependencies noted.
7. **Error Paths Defined**: Failure modes have explicit handling rules.
8. **Security Addressed**: Credentials, secrets, and permissions have explicit rules if applicable.
9. **Verifiable DoD**: Every checklist item is binary and observable.
10. **No Filler**: Every sentence earns its place.
11. **Correct Scope**: Matches exactly what the user needs, no more and no less.
12. **Model-Agnostic**: Works reliably across Claude, GPT, Gemini, and other LLMs.

### 7. DELIVER

Save the engineered prompt as a `.md` file in `prompts/` (create the directory if missing):

- **Filename**: `prompts/<descriptive-slug>.prompt.md` (lowercase, hyphen-separated, 3-6 words max).
- **Header format**:

```markdown
# Prompt: <Title>

> **Purpose**: <One-sentence description of what this prompt instructs an AI to do>
>
> **Version**: 1.0.0 | **Date**: <YYYY-MM-DD>
```

After saving, provide a concise delivery summary covering:

1. **File path**: Where the prompt was saved.
2. **What it does**: 2-3 sentence summary of the prompt's objective.
3. **Key decisions**: Design choices baked into the prompt from discovery and clarification.
4. **How to use**: Instruct the user to attach the file to any AI assistant to execute.
5. **Sections included**: List which adaptive sections were selected and why.

## Gotchas

- Never jump straight to writing without analyzing intent and running codebase/prompt discovery first.
- Never assume missing critical details or use vague instructions like "handle errors appropriately" or "follow best practices."
- Never write the actual implementation or code solution inside the prompt; write instructions for the executor.
- Never deliver a prompt in chat only; always save it to `prompts/<slug>.prompt.md`.
- Maintain self-reference integrity: verify every tool name, parameter, file path, and config key is consistent across all sections.
