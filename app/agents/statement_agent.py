from __future__ import annotations

import re

from app.models.schemas import RequirementStatement


class StatementSegmentationAgent:
    def segment(self, text: str) -> list[RequirementStatement]:
        cleaned = text.replace("\r\n", "\n").strip()
        if not cleaned:
            return [RequirementStatement(id="R001", text="")]

        chunks = self._split_to_chunks(cleaned)

        statements: list[RequirementStatement] = []
        counter = 1
        for chunk in chunks:
            normalized = re.sub(r"^[\-\*\d\.)\s]+", "", chunk).strip()
            if len(normalized) < 10:
                continue
            statements.append(RequirementStatement(id=f"R{counter:03d}", text=normalized))
            counter += 1

        if not statements:
            statements = [RequirementStatement(id="R001", text=cleaned.strip())]
        return statements

    def _split_to_chunks(self, text: str) -> list[str]:
        # Normalize inline numbering into line boundaries (for paragraph-style lists).
        normalized = re.sub(r"\s+(?=(?:\d+[\.)]|[-*])\s+)", "\n", text)

        line_chunks = [line.strip() for line in normalized.split("\n") if line.strip()]
        chunks: list[str] = []
        for line in line_chunks:
            # Split long lines/paragraphs by common sentence boundaries.
            parts = re.split(r"(?<=[.!?;])\s+", line)
            if len(parts) == 1 and len(line) > 220:
                # Fallback: split very long clauses joined with connectors.
                parts = re.split(r"\s+(?=(?:and|but|while|whereas)\s+the\s+)", line, flags=re.IGNORECASE)
            chunks.extend(part.strip() for part in parts if part.strip())
        return chunks
