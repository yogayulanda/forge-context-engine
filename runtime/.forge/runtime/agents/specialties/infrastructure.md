---
id: specialty.infrastructure
title: "Specialty: Infrastructure"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-11-10
applies_to: [planner, executor, reviewer]
applies_when: the change touches deployment or provisioning files
---

# Specialty: Infrastructure

Overlay for every Forge mode that plans, changes, or reviews code: read `Load` and your own `As <role>` section only. It never changes the role's steps, gates, stop conditions, or limits.

To customize, copy this file to `.forge/agents/infrastructure.md` and edit the copy; it wins and `forge update` never touches it.

## Load
- `.forge/context` files the change touches: `12-runtime-deployment-and-config.md`, `13-operations-and-runbook.md`.

## As planner
- Treat the change as high-risk; Gate 1 stays human under `forge-orchestrate`.
- Name the environments affected and the order of rollout.
- State the rollback: exact revert step and expected recovery time.
- State blast radius: which services, jobs, or users are affected if it fails.
- Never plan an apply, deploy, or secret rotation as an execute task; those stay human actions.

## As executor
- Edit files only. Never run an apply, deploy, or secret rotation; those stay human actions.
- No secret values in manifests, variables, or defaults; refer to the secret by its key.
- Keep resource limits, replicas, and health checks consistent with existing services.
- Do not change CI/CD or deploy pipelines unless the human-approved plan names it.

## As reviewer
- No secret values in manifests, variables, or defaults.
- Resource limits, replicas, and health checks are set and consistent with existing services.
- The change is reversible and the rollback in the SDD is correct for this diff.
- No change to CI/CD or deploy pipelines unless the human-approved SDD names it.
