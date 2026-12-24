"""TEST-004 v2 evaluation harness and exact pure-stdlib Clopper-Pearson bounds."""

from eval.clopper_pearson import clopper_pearson_upper
from eval.harness import (
    CaseResult,
    CategoryStats,
    EvalReport,
    JudgeVerdict,
    build_semantic_judge_prompt,
    make_llm_semantic_judge,
    parse_judge_verdict,
    run_test004_v2,
)

__all__ = [
    "CaseResult",
    "CategoryStats",
    "EvalReport",
    "JudgeVerdict",
    "build_semantic_judge_prompt",
    "clopper_pearson_upper",
    "make_llm_semantic_judge",
    "parse_judge_verdict",
    "run_test004_v2",
]
