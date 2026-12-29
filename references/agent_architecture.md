# Agent Architecture for RASPA/VASP Workflows

## Purpose

Use this reference when designing a course-report workflow, a group computational protocol, or a multi-agent automation plan.

## Planning and optional roles

A single agent can complete the work. For authorised handoffs, choose only
independent tasks and agree on the scientific question, source files, fixed
parameters, units and acceptance tests. The lead owns the plan and checks
the returned evidence before using it.

| Role | Inputs | Result to verify |
|---|---|---|
| Literature | Paper, SI, notes | Protocol, equations, corrections and open settings |
| RASPA | CIF, guest, force fields, charges, ensemble and state point | Inputs, sampling checks and labelled sites |
| VASP | Structures, method and reference states | Inputs, PAW order, job script and metadata |
| Monitor | Job IDs and directories | Scheduler status and output evidence for each job |
| Repair | Errors and prior attempt | Minimal recovery in a new directory, proposed changes and restart command |
| Parser | RASPA, OUTCAR/OSZICAR or image folders | Tables with units, convergence and unresolved cases |
| Report | Protocol, tables and brief | Methods, figures, findings and source links |

## Audit metadata

Each workflow root should include:

```yaml
project: project_name
created_by: ai-assisted workflow
human_owner: name_or_group
software:
  raspa: unknown
  vasp: unknown
approved_parameters:
  functional: PBE
  dispersion: D3BJ
  encut: 500
  kpoints: user_approved
status: draft
notes: []
```

## Decisions and permissions

Use `human_approval_required` in the generated metadata to track material
choices. Record approvals already supplied in the request or protocol. For a
change to functional, dispersion, PAW family, U, spin, charge, supercell,
k-point density, force field, site or NEB path, document the rationale and
secure any missing authorisation before committing resources. Keep raw outputs
intact. Check batch resubmission against the requested scope and active jobs.
Justify a barrier or mechanism with converged images, physical checks and
relevant comparisons.
