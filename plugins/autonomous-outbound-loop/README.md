# Autonomous Outbound Loop Plugin

**Author:** Tejas Kembalkar | **Copyright:** 2026 Tejas Kembalkar

Always-on orchestration pattern for outbound: Scout, Writer, Rep, Closer, supervised by Mission Control, with heartbeat cadence and shared memory between ticks.

## Quick start

1. configure-loop - copy config and workspace templates
2. run-loop --mode tick - single safe pass with RoE gate
3. monitor-loop - check queue health and compliance samples

## Layout

- agents: outbound-scout, writer, rep, closer, loop-mission-control
- commands: run-loop, configure-loop, monitor-loop
- skills: heartbeat-cadence, shared-memory, loop-orchestration
- assets: HEARTBEAT, ROE-GATE, config template, strategy playbooks

State persists under workspace/autonomous-loop/.

## Hermes integration

- Optional adapter: `integrations/hermes/adapter.py`
- Feature flag: `HERMES_ENABLED=true`
- Runtime order: governance and RoE checks execute first, then Hermes-backed stage execution
- Shared memory: scout -> writer -> rep -> closer state is persisted through Hermes when enabled
- Failure mode: unhandled stage exceptions trigger Hermes retry/recovery flow instead of immediate hard-fail

## Salesforce dedup extension

- Stub location: `integrations/salesforce_dedup_stub.py`
- Purpose: prevent duplicate pipeline creation by checking existing CRM records before writer/rep stages
- Status: Phase 1 stub (raises `NotImplementedError` until Phase 2 connector work)

## Compliance

The loop does not bypass Rules of Engagement (workable-contact policy). Integrations: Salesforce, Outreach, Glean, ZoomInfo.

