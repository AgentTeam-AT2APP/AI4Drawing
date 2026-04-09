"""
ResearchDigestBuilder — generate a human-readable research digest from ResearchLogic.

The digest is assembled deterministically from the JSON fields; no free LLM generation
is used, so the digest is guaranteed to be consistent with research_logic.json.

Output format: Markdown, four sections:
  1. Research Problem & Objective
  2. Method Pipeline (numbered steps with mechanism)
  3. Evidence & Conclusions (metrics + results)
  4. Limitations & Scope
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from extractors.schemas import ResearchLogic


class ResearchDigestBuilder:
    """Build a structured research digest from a ResearchLogic object."""

    @staticmethod
    def build(logic: "ResearchLogic") -> str:
        """
        Generate the full digest markdown string.

        Args:
            logic: Validated ResearchLogic object

        Returns:
            Markdown-formatted digest string
        """
        sections = [
            ResearchDigestBuilder._header(logic),
            ResearchDigestBuilder._section_problem(logic),
            ResearchDigestBuilder._section_method(logic),
            ResearchDigestBuilder._section_evidence(logic),
            ResearchDigestBuilder._section_limitations(logic),
        ]
        # Add validation warnings if consistency issues exist
        warnings = ResearchDigestBuilder._section_warnings(logic)
        if warnings:
            sections.append(warnings)

        return "\n\n".join(sections)

    # ------------------------------------------------------------------
    # Private section builders
    # ------------------------------------------------------------------

    @staticmethod
    def _header(logic: "ResearchLogic") -> str:
        domain = f" · {logic.meta.domain}" if logic.meta.domain else ""
        logic_type = logic.meta.logic_type.value.replace("_", " ").title()
        return (
            f"# Research Digest\n\n"
            f"**{logic.meta.title}**  \n"
            f"Domain: {logic.meta.domain or 'N/A'}{domain} · Logic Type: {logic_type}"
        )

    @staticmethod
    def _section_problem(logic: "ResearchLogic") -> str:
        lines = ["## 1. Research Problem & Objective"]
        lines.append(f"**Background:** {logic.problem.context}")
        lines.append(f"**Gap:** {logic.problem.gap}")
        lines.append(f"**Objective:** {logic.problem.objective}")

        if logic.claims:
            lines.append("\n**Core Claims:**")
            for claim in logic.claims:
                evidence_refs = (
                    f" *(supported by: {', '.join(claim.supported_by)})*"
                    if claim.supported_by else ""
                )
                lines.append(f"- [{claim.id}] {claim.statement}{evidence_refs}")

        return "\n\n".join(lines) if len(lines) > 1 else lines[0]

    @staticmethod
    def _section_method(logic: "ResearchLogic") -> str:
        lines = ["## 2. Method Pipeline"]

        if not logic.components:
            lines.append("*(No components extracted)*")
            return "\n".join(lines)

        # Group by type for readability
        from collections import defaultdict
        by_type: dict[str, list] = defaultdict(list)
        for comp in logic.components:
            by_type[comp.type.value].append(comp)

        type_order = ["module", "algorithm", "protocol", "data", "tool", "metric"]
        processed = set()

        # Emit in type order, then any remaining types
        ordered_types = [t for t in type_order if t in by_type]
        ordered_types += [t for t in by_type if t not in type_order]

        step = 1
        for type_name in ordered_types:
            comps = by_type[type_name]
            lines.append(f"\n**{type_name.title()} Components:**")
            for comp in comps:
                processed.add(comp.id)
                inputs_str = (
                    f"In: {', '.join(comp.inputs)}" if comp.inputs else ""
                )
                outputs_str = (
                    f"Out: {', '.join(comp.outputs)}" if comp.outputs else ""
                )
                io_str = " · ".join(filter(None, [inputs_str, outputs_str]))
                io_part = f"  \n  *{io_str}*" if io_str else ""
                mech_part = (
                    f"  \n  Mechanism: {comp.mechanism}" if comp.mechanism else ""
                )
                lines.append(
                    f"{step}. **{comp.name}** `[{comp.id}]`{io_part}{mech_part}"
                )
                step += 1

        # Relations summary
        if logic.relations:
            lines.append("\n**Key Relationships:**")
            for rel in logic.relations:
                src_name = next(
                    (c.name for c in logic.components if c.id == rel.source_id),
                    rel.source_id,
                )
                tgt_name = next(
                    (c.name for c in logic.components if c.id == rel.target_id),
                    rel.target_id,
                )
                label = f" — *{rel.label}*" if rel.label else ""
                lines.append(
                    f"- {src_name} `--[{rel.relation_type.value}]-->` "
                    f"{tgt_name}{label}"
                )

        return "\n".join(lines)

    @staticmethod
    def _section_evidence(logic: "ResearchLogic") -> str:
        lines = ["## 3. Evidence & Conclusions"]

        ev = logic.evaluation
        lines.append(f"**Setup:** {ev.setup}")

        if ev.metrics:
            lines.append(f"**Metrics:** {', '.join(ev.metrics)}")

        if ev.baselines:
            lines.append(f"**Baselines:** {', '.join(ev.baselines)}")

        if ev.results:
            lines.append("\n**Key Results:**")
            for result in ev.results:
                baseline_part = (
                    f" (vs. {result.baseline})" if result.baseline else ""
                )
                lines.append(
                    f"- [{result.id}] **{result.metric}**: "
                    f"{result.value}{baseline_part}"
                )
        else:
            lines.append("*(No quantitative results extracted)*")

        return "\n\n".join(
            [lines[0]] + ["\n".join(lines[1:])]
        ) if len(lines) > 1 else lines[0]

    @staticmethod
    def _section_limitations(logic: "ResearchLogic") -> str:
        lines = ["## 4. Limitations & Scope"]

        if logic.limitations:
            for lim in logic.limitations:
                lines.append(f"- {lim}")
        else:
            lines.append("*(No limitations explicitly stated)*")

        return "\n".join(lines)

    @staticmethod
    def _section_warnings(logic: "ResearchLogic") -> str:
        checks = logic.consistency_checks
        all_issues = (
            checks.unresolved_terms
            + checks.dangling_nodes
            + checks.missing_evidence_claims
        )
        if not all_issues:
            return ""

        lines = ["## Consistency Notes"]
        if checks.unresolved_terms:
            lines.append(
                f"- Unresolved/inconsistent terms: "
                f"{', '.join(checks.unresolved_terms)}"
            )
        if checks.dangling_nodes:
            lines.append(
                f"- Components not referenced by any relation: "
                f"{', '.join(checks.dangling_nodes)}"
            )
        if checks.missing_evidence_claims:
            lines.append(
                f"- Claims with missing evidence references: "
                f"{', '.join(checks.missing_evidence_claims)}"
            )
        return "\n".join(lines)
