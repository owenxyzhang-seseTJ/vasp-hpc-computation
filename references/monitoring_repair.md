# Monitoring, Repair, and Resubmission

## Resolve status

Locate the job ID and compare squeue, sacct and the latest output times.
`check_vasp_convergence.py` reports `not_started`, `converged`, `failed_known`,
`incomplete` or `failed_unknown`. `monitor_and_resubmit.py` scans folders with
OUTCAR and can report `restart_candidate` or `needs_review`. Check the final
ionic step, electronic convergence and forces directly. A CONTCAR and submit.sh
can be present while the job is still running.

## Common VASP technical issues

These are examples of technical repairs. Always report the proposed change.

| Symptom | Possible action |
|---|---|
| ionic relaxation hit NSW but forces decreasing | continue from CONTCAR with larger NSW |
| electronic convergence difficult | suggest safer ALGO, larger NELM, or smaller mixing after human approval |
| ZBRENT or line-search issues | suggest smaller POTIM or different IBRION after human approval |
| missing WAVECAR/CHGCAR for restart | restart from structure only |
| NEB image crashes due to bad geometry | inspect and regenerate images |

## Recovery

Keep the scientific settings, charge and spin, cell, force field, sites and
endpoints fixed. Preserve the original directory. Validate the last good geometry
and restart files before staging a new attempt.

`monitor_and_resubmit.py ROOT` prints proposed commands by default. Check
the entire candidate list and the command (default `sbatch submit.sh`).
`--execute` runs it in every candidate directory. Use this only for explicitly
authorised resubmission. Inspect returned job IDs or errors in the scheduler.
