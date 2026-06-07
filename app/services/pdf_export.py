from __future__ import annotations

from datetime import datetime

from app.models.schemas import AnalysisReport


class ReportPdfBuilder:
    def build(self, title: str, report: AnalysisReport, input_text: str) -> bytes:
        lines: list[str] = []
        lines.extend(self._section_header(title))
        lines.append(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append("")
        lines.extend(self._section_header("Executive Summary"))
        lines.append(report.summary or "None")
        lines.append("")
        lines.extend(self._section_header("Statistics"))
        lines.append(f"Statements : {report.stats.statement_count}")
        lines.append(f"Ambiguities: {report.stats.ambiguity_count}")
        lines.append(f"Conflicts  : {report.stats.conflict_count}")
        lines.append("")

        lines.extend(self._section_header("Original Input"))
        lines.append(input_text or "None")
        lines.append("")

        lines.extend(self._section_header("Improved Requirements"))
        if report.improved_requirements:
            for item in report.improved_requirements:
                lines.append(f"- {item.id}: {item.text}")
                lines.append(f"  Summary    : {item.summary}")
                lines.append(
                    f"  Suggestions: {'; '.join(item.suggestions) if item.suggestions else 'None'}"
                )
                lines.append("")
        else:
            lines.append("None")
            lines.append("")

        lines.extend(self._section_header("Ambiguity Issues"))
        if report.ambiguities:
            for item in report.ambiguities:
                lines.append(
                    f"- {item.statement_id} | {item.issue_type} | {item.severity}: {item.explanation}"
                )
                lines.append(f"  Suggested rewrite: {item.suggested_rewrite}")
                lines.append("")
        else:
            lines.append("None")
            lines.append("")

        lines.extend(self._section_header("Conflict Issues"))
        if report.conflicts:
            for item in report.conflicts:
                lines.append(
                    f"- {item.statement_a_id}-{item.statement_b_id} | {item.conflict_type} | {item.severity}: {item.explanation}"
                )
                lines.append(f"  Resolution suggestion: {item.resolution_suggestion}")
                lines.append("")
        else:
            lines.append("None")

        return self._build_multi_page_pdf(lines)

    def _section_header(self, name: str) -> list[str]:
        return [name, "-" * min(len(name), 70)]

    def _build_multi_page_pdf(self, lines: list[str]) -> bytes:
        wrapped = self._wrap_lines(lines=lines, width=95)
        page_size = 48
        pages = [wrapped[i : i + page_size] for i in range(0, len(wrapped), page_size)]
        if not pages:
            pages = [["No content"]]

        font_obj_id = 3
        next_obj_id = 4
        page_obj_ids: list[int] = []
        content_obj_ids: list[int] = []
        objects: dict[int, bytes] = {
            1: b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            font_obj_id: b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        }

        for _ in pages:
            page_obj_ids.append(next_obj_id)
            content_obj_ids.append(next_obj_id + 1)
            next_obj_id += 2

        kids = " ".join(f"{obj_id} 0 R" for obj_id in page_obj_ids)
        objects[2] = (
            f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_obj_ids)} >>\nendobj\n".encode("ascii")
        )

        for page_lines, page_obj_id, content_obj_id in zip(pages, page_obj_ids, content_obj_ids):
            stream = self._build_page_stream(page_lines)
            objects[content_obj_id] = (
                f"{content_obj_id} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii")
                + stream
                + b"\nendstream\nendobj\n"
            )
            objects[page_obj_id] = (
                f"{page_obj_id} 0 obj\n"
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                f"/Resources << /Font << /F1 {font_obj_id} 0 R >> >> /Contents {content_obj_id} 0 R >>\n"
                f"endobj\n"
            ).encode("ascii")

        max_obj_id = max(objects.keys())
        header = b"%PDF-1.4\n"
        body = bytearray(header)
        offsets = [0] * (max_obj_id + 1)

        for obj_id in range(1, max_obj_id + 1):
            obj = objects.get(obj_id)
            if obj is None:
                continue
            offsets[obj_id] = len(body)
            body.extend(obj)

        xref_pos = len(body)
        body.extend(f"xref\n0 {max_obj_id + 1}\n".encode("ascii"))
        body.extend(b"0000000000 65535 f \n")
        for obj_id in range(1, max_obj_id + 1):
            if offsets[obj_id] == 0:
                body.extend(b"0000000000 65535 f \n")
            else:
                body.extend(f"{offsets[obj_id]:010d} 00000 n \n".encode("ascii"))

        trailer = (
            f"trailer\n<< /Size {max_obj_id + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF"
        )
        body.extend(trailer.encode("ascii"))
        return bytes(body)

    def _build_page_stream(self, page_lines: list[str]) -> bytes:
        ops = ["BT", "/F1 11 Tf", "50 792 Td", "14 TL"]
        for line in page_lines:
            escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            ops.append(f"({escaped}) Tj")
            ops.append("T*")
        ops.append("ET")
        return "\n".join(ops).encode("latin-1", errors="replace")

    def _wrap_lines(self, lines: list[str], width: int) -> list[str]:
        out: list[str] = []
        for block in lines:
            if block is None:
                continue
            for raw in str(block).splitlines() or [""]:
                text = raw.strip()
                if not text:
                    out.append("")
                    continue
                while len(text) > width:
                    split_at = text.rfind(" ", 0, width)
                    if split_at <= 0:
                        split_at = width
                    out.append(text[:split_at].strip())
                    text = text[split_at:].strip()
                out.append(text)
        return out
