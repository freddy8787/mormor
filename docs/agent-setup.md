# Agent-to-agent setup

For a single agent, pasting the cheatsheet into the system prompt (or `CLAUDE.md`) is the whole setup. Subagents need a little more — and they are where Mormor saves the most.

## Why subagents are different

Subagents (Claude Code's Task tool, Agent SDK sub-agents) start in a **fresh context**: no parent conversation, no parent system prompt. They *can* load your project `CLAUDE.md`, but a cheatsheet sitting in passive memory doesn't reliably make a subagent follow Mormor. They comply when Mormor is the instruction handed to them up front — models follow the protocol they're addressed in. Leave it only in `CLAUDE.md` and subagents tend to reply in prose, so the savings across hops never happen.

## The rule: Mormor everywhere around the subagent

Three things, all needed:

1. **Hand the cheatsheet to each subagent as direct context.** With the Agent SDK, include the cheatsheet text in each subagent's `AgentDefinition` prompt. In Claude Code, inject it with a `SubagentStart` hook in `settings.json` (optionally scoped per agent with a `matcher`) that emits the cheatsheet as `additionalContext`.
2. **Write the subagent definition in Mormor**, and open it with one line so the agent knows the channel is Mormor — e.g. *"respond using the Mormor cheatsheet provided; every label is a `### ` heading on its own line, content on the next."*
3. **Write the parent's task brief in Mormor** (`### goal:` + `### note:`), so the child meets Mormor on the way *in*, not only in a reference card it might skip.

A good brief delegates rather than pre-solves: the goal, the input, and only the context the child can't infer — no checklist of what to find, no report format. See the [`delegated_chain` example](../examples/delegated-chain.md) for a full 5-hop run.

## Larger fleets

- Only inject the cheatsheet into agents you own; don't push it onto third-party agents.
- Keep a per-agent override where "default to brief" would drop needed detail — e.g. tell a full security reviewer to report every finding, even at low signal.
