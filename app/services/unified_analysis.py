from __future__ import annotations

import logging
from typing import Any

from app.core.config import settings
from app.core.errors import LLMServiceUnavailableError
from app.llm.gemini_client import GeminiClient
from app.models.schemas import (
    AmbiguityIssue,
    AnalysisReport,
    AnalysisStats,
    ConflictIssue,
    ImprovedRequirement,
    RequirementStatement,
)

logger = logging.getLogger(__name__)


class UnifiedRequirementsAnalyzer:
    def __init__(self, llm: GeminiClient) -> None:
        self.llm = llm

    async def analyze(
        self,
        *,
        statements: list[RequirementStatement],
        domain: str | None,
    ) -> AnalysisReport:
        prompt = self._build_prompt(statements=statements, domain=domain)
        try:
            data = await self.llm.generate_json(prompt)
        except LLMServiceUnavailableError as exc:
            logger.warning("Unified analysis primary prompt failed: %s", exc)
            if self._is_quota_or_rate_limit_error(exc):
                return self.build_heuristic_report(
                    statements=statements,
                    domain=domain,
                    failure_reason=str(exc),
                )
            compact_prompt = self._build_compact_prompt(statements=statements, domain=domain)
            try:
                data = await self.llm.generate_json(compact_prompt)
            except Exception as compact_exc:
                logger.warning("Unified analysis compact prompt failed: %s", compact_exc)
                return self.build_heuristic_report(
                    statements=statements,
                    domain=domain,
                    failure_reason=str(compact_exc),
                )
        except Exception as exc:
            logger.warning("Unified analysis primary prompt failed: %s", exc)
            compact_prompt = self._build_compact_prompt(statements=statements, domain=domain)
            try:
                data = await self.llm.generate_json(compact_prompt)
            except Exception as compact_exc:
                logger.warning("Unified analysis compact prompt failed: %s", compact_exc)
                return self.build_heuristic_report(
                    statements=statements,
                    domain=domain,
                    failure_reason=str(compact_exc),
                )

        if not isinstance(data, dict):
            return self.build_heuristic_report(
                statements=statements,
                domain=domain,
                failure_reason="Gemini returned invalid analysis payload",
            )

        ambiguities = self._parse_ambiguities(data.get("ambiguities"), statement_ids={s.id for s in statements})
        conflicts = self._parse_conflicts(data.get("conflicts"), statement_ids={s.id for s in statements})
        statements_typed = self._apply_statement_types(statements, data.get("statement_types"))
        improved = self._parse_rewrites(data.get("improved_requirements"), fallback=statements)
        improved = self._enforce_improvement_quality(
            original=statements,
            improved=improved,
            ambiguities=ambiguities,
            conflicts=conflicts,
        )
        improved = self._resolve_known_conflicts(improved, conflicts)

        summary = str(data.get("summary", "")).strip()
        if not summary:
            summary = self._default_summary(statements=len(statements), ambiguities=len(ambiguities), conflicts=len(conflicts))

        stats = AnalysisStats(
            statement_count=len(statements),
            ambiguity_count=len(ambiguities),
            conflict_count=len(conflicts),
        )

        return AnalysisReport(
            summary=summary,
            stats=stats,
            statements=statements_typed,
            ambiguities=ambiguities,
            conflicts=conflicts,
            improved_requirements=improved,
        )

    def build_heuristic_report(
        self,
        *,
        statements: list[RequirementStatement],
        domain: str | None,
        failure_reason: str | None = None,
    ) -> AnalysisReport:
        ambiguities: list[AmbiguityIssue] = []
        statements_typed = [
            RequirementStatement(
                id=stmt.id,
                text=stmt.text,
                requirement_type=self._classify_statement_type(stmt.text),
            )
            for stmt in statements
        ]
        conflicts = self._heuristic_conflicts(statements_typed)
        rewritten: list[ImprovedRequirement] = []

        for stmt in statements_typed:
            ambiguities.extend(self._heuristic_ambiguities(stmt))
            rewritten.append(
                ImprovedRequirement(
                    id=stmt.id,
                    text=self._heuristic_rewrite(stmt.text),
                    summary="Heuristic rewrite applied due to temporary model limitations.",
                    suggestions=[
                        "Replace vague terms with measurable criteria.",
                        "Confirm role permissions with business stakeholders.",
                    ],
                )
            )

        stats = AnalysisStats(
            statement_count=len(statements),
            ambiguity_count=len(ambiguities),
            conflict_count=len(conflicts),
        )
        reason_hint = self._public_failure_hint(failure_reason)
        summary = (
            f"Analysis completed using resilient heuristic fallback for {domain or 'general software system'} requirements."
            f" Detected {stats.ambiguity_count} likely ambiguity signals and {stats.conflict_count} conflict signals, "
            "and generated clearer requirement rewrites."
            " Please retry later for full model-based reasoning details."
            f"{reason_hint}"
        ).strip()

        return AnalysisReport(
            summary=summary,
            stats=stats,
            statements=statements_typed,
            ambiguities=ambiguities,
            conflicts=conflicts,
            improved_requirements=rewritten,
        )

    def _build_prompt(self, *, statements: list[RequirementStatement], domain: str | None) -> str:
        statement_block = "\n".join(f"- {s.id}: {s.text}" for s in statements)
        return f"""
You are a senior software requirements quality analyzer.
Domain: {domain or 'general software system'}

Analyze all requirement statements below in a SINGLE pass and return ONE valid JSON object.

Statements:
{statement_block}

Rules:
- Classify each statement as functional or non-functional.
- Detect ambiguities per statement.
- Detect conflicts between statement pairs (max {settings.max_conflict_pairs} pairs considered).
- Rewrite each statement to be unambiguous, testable, and implementation-neutral.
- improved_requirements must be rewritten statements and must not copy original text unchanged.
- Resolve contradictory rules into consistent requirements.
- The full improved_requirements set must be conflict-free as a whole.
- Use clear RFC-2119 style language: shall / shall not.
- Avoid vague words in improved_requirements: fast, quick, some, things, etc, user-friendly, critical data.
- Return exactly one improved requirement for each original statement ID.
- If none found for a section, return empty list.
- Output must be strict JSON only. No markdown.

Required JSON shape:
{{
  "summary": "3-5 lines concise executive summary",
    "statement_types": [
        {{
            "id": "R001",
            "requirement_type": "functional|non-functional"
        }}
    ],
  "ambiguities": [
    {{
      "statement_id": "R001",
      "term": "...",
      "issue_type": "vague|non-testable|subjective|incomplete|weak-quantifier|unknown",
      "severity": "low|medium|high",
      "explanation": "...",
      "suggested_rewrite": "..."
    }}
  ],
  "conflicts": [
    {{
      "statement_a_id": "R001",
      "statement_b_id": "R002",
      "conflict_type": "logical|constraint|timing|priority|scope|resource|unknown",
      "severity": "low|medium|high",
      "explanation": "...",
      "resolution_suggestion": "..."
    }}
  ],
  "improved_requirements": [
        {{
            "id": "R001",
            "text": "...",
            "summary": "what was improved",
            "suggestions": ["actionable suggestion 1", "actionable suggestion 2"]
        }}
  ]
}}
""".strip()

    def _build_compact_prompt(self, *, statements: list[RequirementStatement], domain: str | None) -> str:
        statement_block = "\n".join(f"{s.id}: {s.text}" for s in statements)
        return f"""
Return ONLY valid JSON.
Domain: {domain or 'general software system'}
Statements:
{statement_block}

JSON schema:
{{
    "summary": "string",
    "statement_types": [{{"id":"R001","requirement_type":"functional|non-functional"}}],
    "ambiguities": [{{"statement_id":"R001","term":"string","issue_type":"vague|non-testable|subjective|incomplete|weak-quantifier|unknown","severity":"low|medium|high","explanation":"string","suggested_rewrite":"string"}}],
    "conflicts": [{{"statement_a_id":"R001","statement_b_id":"R002","conflict_type":"logical|constraint|timing|priority|scope|resource|unknown","severity":"low|medium|high","explanation":"string","resolution_suggestion":"string"}}],
    "improved_requirements": [{{"id":"R001","text":"string","summary":"string","suggestions":["string"]}}]
}}
""".strip()

    def _apply_statement_types(self, statements: list[RequirementStatement], value: Any) -> list[RequirementStatement]:
        rows = value if isinstance(value, list) else []
        type_by_id: dict[str, str] = {}
        for row in rows:
            if not isinstance(row, dict):
                continue
            stmt_id = str(row.get("id", "")).strip()
            if not stmt_id:
                continue
            raw_type = str(row.get("requirement_type", "")).strip().lower()
            if raw_type not in {"functional", "non-functional"}:
                continue
            type_by_id[stmt_id] = raw_type

        output: list[RequirementStatement] = []
        for item in statements:
            req_type = type_by_id.get(item.id) or self._classify_statement_type(item.text)
            output.append(RequirementStatement(id=item.id, text=item.text, requirement_type=req_type))
        return output

    def _classify_statement_type(self, text: str) -> str:
        lower = text.lower()
        non_functional_markers = [
            "response time",
            "latency",
            "throughput",
            "availability",
            "uptime",
            "performance",
            "scalability",
            "security",
            "encrypt",
            "compliance",
            "audit",
            "privacy",
            "reliability",
            "maintainability",
            "usability",
            "access control",
            "rbac",
        ]
        functional_markers = [
            "create",
            "read",
            "update",
            "delete",
            "login",
            "log in",
            "sign up",
            "signup",
            "register",
            "generate",
            "upload",
            "download",
            "manage",
            "view",
            "edit",
        ]

        if any(marker in lower for marker in non_functional_markers):
            return "non-functional"
        if any(marker in lower for marker in functional_markers):
            return "functional"
        return "unknown"

    def _parse_ambiguities(self, value: Any, statement_ids: set[str]) -> list[AmbiguityIssue]:
        rows = value if isinstance(value, list) else []
        issues: list[AmbiguityIssue] = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            statement_id = str(row.get("statement_id", "")).strip()
            if statement_id not in statement_ids:
                continue
            try:
                issues.append(
                    AmbiguityIssue(
                        statement_id=statement_id,
                        term=str(row.get("term", "")).strip(),
                        issue_type=self._ambiguity_type(str(row.get("issue_type", "unknown"))),
                        severity=self._severity(str(row.get("severity", "medium"))),
                        explanation=str(row.get("explanation", "")).strip(),
                        suggested_rewrite=str(row.get("suggested_rewrite", "")).strip(),
                    )
                )
            except Exception:
                continue
        return issues

    def _parse_conflicts(self, value: Any, statement_ids: set[str]) -> list[ConflictIssue]:
        rows = value if isinstance(value, list) else []
        issues: list[ConflictIssue] = []
        seen: set[tuple[str, str]] = set()
        for row in rows:
            if not isinstance(row, dict):
                continue
            a_id = str(row.get("statement_a_id", "")).strip()
            b_id = str(row.get("statement_b_id", "")).strip()
            if a_id == b_id or a_id not in statement_ids or b_id not in statement_ids:
                continue
            pair = tuple(sorted((a_id, b_id)))
            if pair in seen:
                continue
            seen.add(pair)
            try:
                issues.append(
                    ConflictIssue(
                        statement_a_id=a_id,
                        statement_b_id=b_id,
                        conflict_type=self._conflict_type(str(row.get("conflict_type", "unknown"))),
                        severity=self._severity(str(row.get("severity", "medium"))),
                        explanation=str(row.get("explanation", "")).strip(),
                        resolution_suggestion=str(row.get("resolution_suggestion", "")).strip(),
                    )
                )
            except Exception:
                continue
        return issues

    def _parse_rewrites(self, value: Any, fallback: list[RequirementStatement]) -> list[ImprovedRequirement]:
        rows = value if isinstance(value, list) else []
        by_id: dict[str, ImprovedRequirement] = {
            item.id: ImprovedRequirement(
                id=item.id,
                text=item.text,
                summary="Rewritten for clarity and testability.",
                suggestions=["Add measurable acceptance criteria."],
            )
            for item in fallback
        }
        for row in rows:
            if not isinstance(row, dict):
                continue
            stmt_id = str(row.get("id", "")).strip()
            rewritten = str(row.get("text", "")).strip()
            if stmt_id not in by_id or not rewritten:
                continue
            summary = str(row.get("summary", "")).strip() or "Rewritten for clarity and testability."
            suggestions_raw = row.get("suggestions")
            suggestions = [str(s).strip() for s in suggestions_raw] if isinstance(suggestions_raw, list) else []
            suggestions = [s for s in suggestions if s][:5]
            if not suggestions:
                suggestions = ["Add measurable acceptance criteria."]
            by_id[stmt_id] = ImprovedRequirement(
                id=stmt_id,
                text=rewritten,
                summary=summary,
                suggestions=suggestions,
            )
        return [by_id[item.id] for item in fallback]

    def _enforce_improvement_quality(
        self,
        *,
        original: list[RequirementStatement],
        improved: list[ImprovedRequirement],
        ambiguities: list[AmbiguityIssue],
        conflicts: list[ConflictIssue],
    ) -> list[ImprovedRequirement]:
        original_map = {item.id: item.text for item in original}
        improved_map = {item.id: item for item in improved}
        ambiguous_ids = {item.statement_id for item in ambiguities}
        conflicting_ids = {item.statement_a_id for item in conflicts} | {item.statement_b_id for item in conflicts}

        output: list[ImprovedRequirement] = []
        for item in original:
            baseline = str(original_map.get(item.id, "")).strip()
            current = improved_map.get(item.id)
            candidate = str(current.text if current else "").strip()
            needs_rewrite = False

            if not candidate:
                needs_rewrite = True
            if candidate.casefold() == baseline.casefold():
                needs_rewrite = True
            if (item.id in ambiguous_ids or item.id in conflicting_ids) and self._has_ambiguity_markers(candidate):
                needs_rewrite = True

            final_text = self._heuristic_rewrite(baseline) if needs_rewrite else candidate
            final_summary = (
                "Rewritten to reduce ambiguity/conflict and improve testability."
                if needs_rewrite
                else (current.summary if current else "Rewritten for clarity and testability.")
            )
            final_suggestions = (
                ["Define explicit role rules.", "Add measurable acceptance criteria."]
                if needs_rewrite
                else (current.suggestions if current and current.suggestions else ["Add measurable acceptance criteria."])
            )
            output.append(
                ImprovedRequirement(
                    id=item.id,
                    text=final_text,
                    summary=final_summary,
                    suggestions=final_suggestions[:5],
                )
            )

        return output

    def _has_ambiguity_markers(self, text: str) -> bool:
        lower = text.lower()
        markers = ["fast", "quick", "some", "things", "etc", "critical data", "user-friendly"]
        return any(marker in lower for marker in markers)

    def _resolve_known_conflicts(
        self,
        statements: list[ImprovedRequirement],
        conflicts: list[ConflictIssue],
    ) -> list[ImprovedRequirement]:
        by_id = {item.id: item.text for item in statements}
        policies_by_id = {
            item.id: self._extract_access_policies(item)
            for item in statements
        }

        for conflict in conflicts:
            a_id = conflict.statement_a_id
            b_id = conflict.statement_b_id
            a_policies = policies_by_id.get(a_id, [])
            b_policies = policies_by_id.get(b_id, [])
            for a_stmt_id, a_subject, a_action, a_polarity in a_policies:
                for b_stmt_id, b_subject, b_action, b_polarity in b_policies:
                    if a_subject != b_subject or a_action != b_action:
                        continue
                    if a_polarity == b_polarity:
                        continue

                    deny_id = a_stmt_id if a_polarity == "deny" else b_stmt_id
                    allow_id = b_stmt_id if a_polarity == "deny" else a_stmt_id

                    if a_action == "signup":
                        by_id[deny_id] = (
                            f"The {a_subject} shall not self-sign up. "
                            "Account provisioning shall be performed by authorized HR/admin users only."
                        )
                        by_id[allow_id] = (
                            f"The system shall allow {a_subject} login only after account provisioning and role validation."
                        )
                    else:
                        by_id[deny_id] = (
                            f"The {a_subject} shall not {a_action} unless explicitly authorized by role-based access control."
                        )
                        by_id[allow_id] = (
                            f"The system shall enforce role-based access control for {a_subject} {a_action} operations."
                        )

        out: list[ImprovedRequirement] = []
        for item in statements:
            final_text = by_id.get(item.id, item.text)
            summary = item.summary
            suggestions = list(item.suggestions)
            if final_text != item.text:
                summary = "Rewritten to resolve conflict with another statement."
                suggestions = [
                    "Keep one definitive policy per role/action.",
                    "Validate with HR/security stakeholders.",
                ]
            out.append(
                ImprovedRequirement(
                    id=item.id,
                    text=final_text,
                    summary=summary,
                    suggestions=suggestions[:5],
                )
            )
        return out

    def _default_summary(self, *, statements: int, ambiguities: int, conflicts: int) -> str:
        return (
            f"Analysis completed for {statements} statements. "
            f"Detected {ambiguities} ambiguities and {conflicts} conflicts. "
            "Prioritize high-severity issues first and validate rewrites with domain stakeholders."
        )

    def _severity(self, value: str) -> str:
        v = value.strip().lower()
        return v if v in {"low", "medium", "high"} else "medium"

    def _ambiguity_type(self, value: str) -> str:
        v = value.strip().lower()
        allowed = {"vague", "non-testable", "subjective", "incomplete", "weak-quantifier", "unknown"}
        return v if v in allowed else "unknown"

    def _conflict_type(self, value: str) -> str:
        v = value.strip().lower()
        allowed = {"logical", "constraint", "timing", "priority", "scope", "resource", "unknown"}
        return v if v in allowed else "unknown"

    def _is_quota_or_rate_limit_error(self, exc: Exception) -> bool:
        text = str(exc).lower()
        markers = ["429", "quota", "rate", "resource_exhausted", "too many requests"]
        return any(marker in text for marker in markers)

    def _heuristic_ambiguities(self, statement: RequirementStatement) -> list[AmbiguityIssue]:
        lower = statement.text.lower()
        markers = [
            ("fast", "vague", "high", "The term 'fast' is not measurable without a timing threshold."),
            ("quick", "vague", "medium", "The term 'quick' is subjective and needs measurable limits."),
            ("some", "incomplete", "medium", "The word 'some' leaves scope undefined."),
            ("things", "incomplete", "medium", "The word 'things' is unclear and not testable."),
            ("critical data", "non-testable", "high", "'Critical data' must be explicitly listed by field name."),
            ("user-friendly", "subjective", "medium", "'User-friendly' is subjective without usability criteria."),
            ("etc", "incomplete", "medium", "'etc' indicates missing explicit requirements."),
        ]

        issues: list[AmbiguityIssue] = []
        for term, issue_type, severity, explanation in markers:
            if term not in lower:
                continue
            issues.append(
                AmbiguityIssue(
                    statement_id=statement.id,
                    term=term,
                    issue_type=issue_type,
                    severity=severity,
                    explanation=explanation,
                    suggested_rewrite=(
                        "Replace vague words with measurable constraints, explicit scope, and named fields/roles."
                    ),
                )
            )
            if len(issues) >= 4:
                break
        return issues

    def _heuristic_rewrite(self, text: str) -> str:
        rewritten = text.strip()
        if not rewritten:
            return text

        lowered = rewritten.lower()
        if lowered.startswith("i want to"):
            rewritten = "The system shall" + rewritten[9:]
        elif lowered.startswith("i want"):
            rewritten = "The system shall" + rewritten[6:]

        rewritten = rewritten.replace("can not", "shall not")
        rewritten = rewritten.replace("cannot", "shall not")
        rewritten = rewritten.replace("some", "specific")
        rewritten = rewritten.replace("things", "operations")

        if not rewritten.endswith("."):
            rewritten += "."
        rewritten += " Access control rules and protected fields shall be explicitly listed and testable."
        return rewritten

    def _heuristic_conflicts(self, statements: list[RequirementStatement]) -> list[ConflictIssue]:
        policies: list[tuple[str, str, str, str]] = []
        for stmt in statements:
            policies.extend(self._extract_access_policies(stmt))

        conflicts: list[ConflictIssue] = []
        seen: set[tuple[str, str, str]] = set()
        for i in range(len(policies)):
            a_stmt, a_subject, a_action, a_polarity = policies[i]
            for j in range(i + 1, len(policies)):
                b_stmt, b_subject, b_action, b_polarity = policies[j]
                if a_subject != b_subject or a_action != b_action:
                    continue
                if a_polarity == b_polarity:
                    continue
                key = tuple(sorted((a_stmt, b_stmt)) + [f"{a_subject}:{a_action}"])
                if key in seen:
                    continue
                seen.add(key)
                conflicts.append(
                    ConflictIssue(
                        statement_a_id=a_stmt,
                        statement_b_id=b_stmt,
                        conflict_type="logical",
                        severity="high",
                        explanation=(
                            f"Contradictory rule for {a_subject} and action '{a_action}': one statement allows it "
                            "while another forbids it."
                        ),
                        resolution_suggestion=(
                            f"Define one definitive policy for {a_subject} {a_action} permission and remove the opposite statement."
                        ),
                    )
                )
        return conflicts

    def _extract_access_policies(self, statement: RequirementStatement) -> list[tuple[str, str, str, str]]:
        text = statement.text.lower()
        subjects: list[str] = []
        if "employee" in text:
            subjects.append("employee")
        if "hr" in text or "human resource" in text:
            subjects.append("hr")
        if "admin" in text:
            subjects.append("admin")
        if not subjects:
            subjects.append("user")

        actions: list[str] = []
        if any(token in text for token in ["sign up", "signup", "register"]):
            actions.append("signup")
        if any(token in text for token in ["log in", "login", "sign in"]):
            actions.append("login")

        if not actions:
            return []

        negative_markers = ["cannot", "can not", "shall not", "must not", "not allowed", "forbidden"]
        polarity = "deny" if any(marker in text for marker in negative_markers) else "allow"

        return [(statement.id, subject, action, polarity) for subject in subjects for action in actions]

    def _public_failure_hint(self, failure_reason: str | None) -> str:
        if not failure_reason:
            return ""

        text = failure_reason.lower()
        if "resource_exhausted" in text or "prepayment credits are depleted" in text:
            return " Model API credits are exhausted. Please top up billing in Google AI Studio."
        if "429" in text or "too many requests" in text or "quota" in text or "rate" in text:
            return " Model API quota/rate limit reached. Please wait and retry."
        if "503" in text or "unavailable" in text:
            return " Model service is temporarily unavailable. Please retry shortly."
        return " Temporary model issue occurred while generating full analysis."
