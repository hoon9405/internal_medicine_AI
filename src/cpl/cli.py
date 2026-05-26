"""CLI for CPL audit. Usage: `cpl audit --task aki_24h --output results/`."""
from __future__ import annotations
import json
from pathlib import Path

import click
import numpy as np
import pandas as pd

from cpl import CohortLibrary
from rsap import variance_decomp, prrr, lopo_summary
from rsap.nulls import null_a_size_matched, null_b_stratum_matched, null_prrr_distribution


@click.group()
def main():
    """CPL audit CLI."""


@main.command()
@click.option("--spec", required=True, type=click.Path(exists=True), help="Path to perturbations TOML.")
@click.option("--task", required=True, type=str, help="Task ID (e.g., aki_24h).")
def list_perturbations(spec: str, task: str):
    """List perturbations for a given task."""
    lib = CohortLibrary.from_toml(spec)
    perts = lib.for_task(task, tier="minimal_plausible")
    click.echo(f"Task: {task}")
    click.echo(f"Found {len(perts)} Minimal Plausible perturbations:")
    for p in perts:
        click.echo(f"  [{p.id}] {p.description}")
        click.echo(f"        provenance: {p.provenance}")
        click.echo(f"        filter: {p.filter}")


@main.command()
@click.option("--results", required=True, type=click.Path(exists=True),
              help="Path to AUROC results JSON or CSV with columns model,perturbation,seed,auroc.")
@click.option("--default-pert", default="P1", type=str, help="ID of the default perturbation.")
@click.option("--epsilon", default=1e-3, type=float, help="PRRR tie tolerance.")
@click.option("--n-bootstrap", default=1000, type=int, help="Bootstrap resamples for H1 ratio CI.")
@click.option("--output", required=True, type=click.Path(), help="Output JSON path.")
def compute(results: str, default_pert: str, epsilon: float, n_bootstrap: int, output: str):
    """Compute PRRR + variance decomposition + LOPO from a results table."""
    df = pd.read_csv(results) if results.endswith(".csv") else pd.read_json(results)
    required = {"model", "perturbation", "seed", "auroc"}
    missing = required - set(df.columns)
    if missing:
        raise click.ClickException(f"missing columns: {missing}")

    models = sorted(df.model.unique())
    perts = sorted(df.perturbation.unique())
    seeds = sorted(df.seed.unique())
    M, P, S = len(models), len(perts), len(seeds)
    auroc = np.full((M, P, S), np.nan)
    for i, m in enumerate(models):
        for p_idx, p in enumerate(perts):
            for s_idx, s in enumerate(seeds):
                row = df[(df.model == m) & (df.perturbation == p) & (df.seed == s)]
                if len(row) == 1:
                    auroc[i, p_idx, s_idx] = row.iloc[0].auroc
                else:
                    raise click.ClickException(f"Expected 1 row for ({m},{p},{s}); got {len(row)}")

    if default_pert not in perts:
        raise click.ClickException(f"default_pert {default_pert} not in {perts}")
    default_idx = perts.index(default_pert)

    # PRRR (point estimate from seed-averaged AUROCs).
    auroc_avg = auroc.mean(axis=2)
    prrr_value = prrr(auroc_avg, epsilon=epsilon)

    vd = variance_decomp(auroc, default_pert_idx=default_idx, n_bootstrap=n_bootstrap)
    lopo = lopo_summary(auroc, default_pert_idx=default_idx, epsilon=epsilon)

    out = {
        "models": models,
        "perturbations": perts,
        "seeds": seeds,
        "default_perturbation": default_pert,
        "epsilon": epsilon,
        "prrr": prrr_value,
        "variance_decomp": {
            "var_perturbation": vd.var_perturbation,
            "var_seed": vd.var_seed,
            "ratio": vd.ratio,
            "ratio_ci_lo": vd.ratio_ci_lo,
            "ratio_ci_hi": vd.ratio_ci_hi,
            "n_bootstrap": vd.n_bootstrap,
        },
        "lopo": {
            "prrr_min": lopo.prrr_min,
            "prrr_median": lopo.prrr_median,
            "prrr_max": lopo.prrr_max,
            "ratio_min": lopo.ratio_min,
            "ratio_median": lopo.ratio_median,
            "ratio_max": lopo.ratio_max,
            "n_perturbations": lopo.n_perturbations,
        },
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w") as f:
        json.dump(out, f, indent=2)
    click.echo(f"Audit JSON written to: {output}")
    click.echo(f"PRRR: {prrr_value:.4f}")
    click.echo(f"H1 ratio: {vd.ratio:.3f}  [95% CI: {vd.ratio_ci_lo:.3f}, {vd.ratio_ci_hi:.3f}]")
    click.echo(f"LOPO PRRR range: [{lopo.prrr_min:.4f}, {lopo.prrr_max:.4f}]")


if __name__ == "__main__":
    main()
