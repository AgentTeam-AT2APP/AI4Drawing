"""
Validation logic for roadmap extraction schemas.

v3 addition: ResearchValidator — three independent checks for ResearchLogic objects.
Each check returns a ValidationResult (ok, issues) and never raises exceptions,
allowing callers to decide how strictly to enforce failures.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .schemas import ResearchLogic


@dataclass
class ValidationResult:
    ok: bool
    issues: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.ok


# ---------------------------------------------------------------------------
# Individual check functions
# ---------------------------------------------------------------------------

def validate_reference_integrity(logic: "ResearchLogic") -> ValidationResult:
    """
    Check that every source_id / target_id in relations exists in components.

    This catches cases where the LLM hallucinated a relation referencing a
    component that was never defined.
    """
    component_ids = logic.get_component_ids()
    issues: list[str] = []

    for rel in logic.relations:
        if rel.source_id not in component_ids:
            issues.append(
                f"Relation references undefined source component: '{rel.source_id}'"
            )
        if rel.target_id not in component_ids:
            issues.append(
                f"Relation references undefined target component: '{rel.target_id}'"
            )

    return ValidationResult(ok=len(issues) == 0, issues=issues)


def validate_main_chain(logic: "ResearchLogic") -> ValidationResult:
    """
    Check that a logical main chain exists: at least one component is
    reachable from the problem context AND also leads to evaluation.

    Heuristic approach (no explicit problem→component links in schema):
    - At least one component must have a non-empty mechanism (implies it
      is substantive, not a placeholder).
    - At least one relation of type 'verification' or 'causal' must exist
      (implies there is an evaluation/verification step).
    - evaluation.results must be non-empty (implies conclusions were drawn).

    This is intentionally lenient — strict graph reachability would require
    explicit problem→component edges which v3 schema does not model.
    """
    issues: list[str] = []

    # At least one component with a mechanism description
    has_mechanism = any(
        c.mechanism and c.mechanism.strip() for c in logic.components
    )
    if not has_mechanism:
        issues.append(
            "No component has a 'mechanism' description — "
            "main method chain cannot be verified."
        )

    # At least one verification or causal relation
    from .schemas import RelationType
    strong_relations = [
        r for r in logic.relations
        if r.relation_type in (RelationType.verification, RelationType.causal)
    ]
    if not strong_relations:
        issues.append(
            "No 'verification' or 'causal' relation found — "
            "evaluation linkage is missing from the logic chain."
        )

    # Evaluation must have at least one result
    if not logic.evaluation.results:
        issues.append(
            "evaluation.results is empty — "
            "no concrete evidence for the research conclusions."
        )

    return ValidationResult(ok=len(issues) == 0, issues=issues)


def validate_claim_evidence(logic: "ResearchLogic") -> ValidationResult:
    """
    Check that every id listed in claims[*].supported_by exists in
    evaluation.results[*].id.

    Claims that reference non-existent results are unsupported and should
    be flagged.
    """
    result_ids = logic.get_result_ids()
    issues: list[str] = []

    for claim in logic.claims:
        for ref_id in claim.supported_by:
            if ref_id not in result_ids:
                issues.append(
                    f"Claim '{claim.id}' references non-existent result id: '{ref_id}'"
                )

    return ValidationResult(ok=len(issues) == 0, issues=issues)


# ---------------------------------------------------------------------------
# Composite validator
# ---------------------------------------------------------------------------

@dataclass
class ResearchValidationReport:
    reference_integrity: ValidationResult
    main_chain: ValidationResult
    claim_evidence: ValidationResult

    @property
    def all_ok(self) -> bool:
        return (
            self.reference_integrity.ok
            and self.main_chain.ok
            and self.claim_evidence.ok
        )

    @property
    def all_issues(self) -> list[str]:
        return (
            self.reference_integrity.issues
            + self.main_chain.issues
            + self.claim_evidence.issues
        )

    def summary(self) -> str:
        lines = []
        checks = [
            ("reference_integrity", self.reference_integrity),
            ("main_chain", self.main_chain),
            ("claim_evidence", self.claim_evidence),
        ]
        for name, result in checks:
            status = "PASS" if result.ok else "FAIL"
            lines.append(f"  [{status}] {name}")
            for issue in result.issues:
                lines.append(f"         - {issue}")
        return "\n".join(lines)


def validate_research_logic(logic: "ResearchLogic") -> ResearchValidationReport:
    """
    Run all three validation checks and return a combined report.

    Args:
        logic: Validated ResearchLogic Pydantic object

    Returns:
        ResearchValidationReport with results of all three checks
    """
    return ResearchValidationReport(
        reference_integrity=validate_reference_integrity(logic),
        main_chain=validate_main_chain(logic),
        claim_evidence=validate_claim_evidence(logic),
    )
