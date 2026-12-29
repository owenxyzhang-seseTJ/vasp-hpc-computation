---
name: vasp-hpc-computation
description: Plan, run, monitor and analyse porous-material calculations with VASP, RASPA and CI-NEB. Use for literature protocols, adsorption energies, diffusion barriers, convergence and restart diagnosis, result parsing, and Slurm jobs over SSH.
metadata:
  framework_agnostic: true
---

# VASP HPC Computation

Start from the requested result, existing data and authorised decisions. Choose
the calculations or checks that can change the answer. Reuse compatible runs,
resolve routine details from project records and adapt the plan as evidence
arrives. Parsing an OUTCAR can be a complete task. For an end-to-end study,
follow through to validated results and their physical interpretation.

## Choose the relevant work

Use individual scripts directly. Combine stages when their inputs depend on
one another. Consult [project planning](references/agent_architecture.md) for
optional roles, provenance and handoffs. `scripts/generate_project_skeleton.py`
creates a draft tree and preserves existing files.

- **Literature.** [Extract settings](references/literature_extraction.md)
  with `scripts/extract_methods_from_text.py`. Check units, signs, corrections
  and ambiguous matches against the paper or SI. Separate reported settings
  from proposed choices.
- **Sites and loading.** For [RASPA](references/raspa_workflow.md), check CIF
  activation, force fields, charges, periodic cell size, ensemble, guest,
  temperature, pressure or loading, equilibration and sampling. Read
  `scripts/parse_raspa_output.py` summaries against the original units, block
  averages and component names. Preserve site identity, periodic images and
  orientation when transferring selected configurations.
- **Adsorption energy.** Use the [VASP guide](references/vasp_workflow.md).
  Check chemistry, magnetic states and comparable convergence evidence.
  For new systems compare relevant literature, PAW order, ENCUT, KPOINTS,
  ISMEAR/SIGMA, dispersion, ISPIN/MAGMOM and LREAL before adapting
  `templates/INCAR.opt`. Check `scripts/check_vasp_convergence.py` and
  `scripts/parse_vasp_energy.py` against actual forces, electronic convergence
  and final structures. Timing markers are hints. The batch parser uses
  OSZICAR only if the tree has no OUTCAR. Verify a consistent energy reference
  and unique labels, then use `scripts/calc_adsorption_energy.py` for
  [E(host+nG) − E(host) − nE(G)] / n. Report units and negative sign for binding.
- **Diffusion.** For [CI-NEB](references/neb_workflow.md), verify minima,
  composition, cell, atom order, periodic continuity and image geometry.
  Adapt `templates/INCAR.neb` to the system and build. Check each image,
  including both endpoints, and inspect the saddle and forces before reporting
  E_TS − E_IS. `scripts/parse_neb_barrier.py` falls back to OSZICAR per image
  and references the first available energy. Resolve missing images before
  interpreting a profile.

## Run and monitor

Use the repository root as the skill directory. For remote work set HPC_USER
and the SSH alias HPC_HOST (default `hpc-login`) via the environment or
`~/.config/vasp-hpc-computation/env`. See [configuration](README.md) and
`.env.example` for CONFIG_FILE, HPC_DATA_ROOT, HPC_SUBMIT_SCRIPT and HPC_JOB_LOG.

- Verify `bin/hpc-connect --check`, then use `bin/hpc-connect COMMAND ...` to
  inspect the target, modules and queue. Match partition, resources and VASP_MODULE
  to the cluster. Check the executable in `templates/submit_opt.sh` (vasp_std)
  or `templates/submit_neb.sh` (vasp_neb) and the task count per NEB image.
- Use `bin/hpc-upload LOCAL REMOTE` and, for authorised submissions,
  `bin/hpc-submit JOB_DIR [sbatch options]`. Check the returned job ID and
  JSONL record in HPC_JOB_LOG. For a submission request return the ID and path.
  For a result request monitor with `bin/hpc-monitor [FILTER]`, reconcile
  squeue and sacct with outputs, and use `bin/hpc-download REMOTE LOCAL`.
  Resume from logged IDs across sessions and check for active duplicates.
- For [repair](references/monitoring_repair.md) preserve the failed attempt.
  `scripts/monitor_and_resubmit.py` previews by default. Use `--execute` only
  for explicitly authorised resubmission after checking every candidate, its
  submission script and the queue. Keep the physical model fixed during
  technical recovery. Record deviations and resolve material scientific
  choices against the user's approved protocol.

## Verify and deliver

Keep raw outputs intact and derived data under `analysis/`, `parsed/` or a
new attempt. Test new scripts on a representative case. Record inputs,
versions, decisions, timestamps, commands, convergence and units in
`workflow_log.md` or `metadata.yaml`. Deliver the requested script with usage,
a runnable plan with validation criteria, or the verified tables and
interpretation. Use the [report guide](references/report_writing.md) for
course or group documentation.
