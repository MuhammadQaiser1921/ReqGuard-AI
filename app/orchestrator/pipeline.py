from __future__ import annotations

from app.agents.statement_agent import StatementSegmentationAgent
from app.core.errors import LLMServiceUnavailableError
from app.llm.gemini_client import GeminiClient
from app.models.schemas import AnalysisReport, AnalyzeRequest
from app.services.unified_analysis import UnifiedRequirementsAnalyzer


class RequirementsAnalysisPipeline:
    def __init__(self) -> None:
        llm = GeminiClient()
        self.llm = llm
        self.statement_agent = StatementSegmentationAgent()
        self.unified_analyzer = UnifiedRequirementsAnalyzer(llm)

    async def is_ready(self) -> bool:
        return await self.llm.is_available()

    async def run(self, request: AnalyzeRequest) -> AnalysisReport:
        if not await self.is_ready():
            raise LLMServiceUnavailableError("Gemini service is not reachable")

        statements = self.statement_agent.segment(request.text)
        try:
            return await self.unified_analyzer.analyze(statements=statements, domain=request.domain)
        except Exception as exc:
            return self.unified_analyzer.build_heuristic_report(
                statements=statements,
                domain=request.domain,
                failure_reason=str(exc),
            )
