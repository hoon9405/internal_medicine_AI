from dataclasses import dataclass, field
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class PerturbationSpec:
    id: str
    description: str
    provenance: str
    filter: str
    applied_to: tuple[str, ...]
    tier: str = "minimal_plausible"


@dataclass
class CohortLibrary:
    perturbations: list[PerturbationSpec] = field(default_factory=list)
    tasks: dict[str, dict] = field(default_factory=dict)

    @classmethod
    def from_toml(cls, path: str | Path) -> "CohortLibrary":
        path = Path(path)
        with path.open("rb") as f:
            raw = tomllib.load(f)

        tasks = raw.get("task", {})

        perturbations = []
        pert_section = raw.get("perturbation", {})
        for tier, items in pert_section.items():
            for name, body in items.items():
                applied_to = body.get("applied_to")
                if applied_to is None:
                    applied_to = tuple(tasks.keys())
                else:
                    applied_to = tuple(applied_to)
                perturbations.append(
                    PerturbationSpec(
                        id=body["id"],
                        description=body["description"],
                        provenance=body["provenance"],
                        filter=body["filter"],
                        applied_to=applied_to,
                        tier=tier,
                    )
                )

        ids = [p.id for p in perturbations]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate perturbation IDs in {path}: {ids}")

        return cls(perturbations=perturbations, tasks=tasks)

    def for_task(self, task_id: str, tier: str | None = None) -> list[PerturbationSpec]:
        out = [p for p in self.perturbations if task_id in p.applied_to]
        if tier is not None:
            out = [p for p in out if p.tier == tier]
        return out

    def by_id(self, pert_id: str) -> PerturbationSpec:
        for p in self.perturbations:
            if p.id == pert_id:
                return p
        raise KeyError(pert_id)
