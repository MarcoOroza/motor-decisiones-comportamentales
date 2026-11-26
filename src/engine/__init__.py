"""Módulo del motor de decisiones y auditoría."""
from src.engine.rules import (
    PolicyParameters,
    REASON_CODES,
    DECISION_NAMES,
    ESTATUS_CUENTA,
    evaluate_rule_1_knockout,
    evaluate_rule_2_contencion,
    evaluate_rule_3_mitigacion,
    evaluate_rule_4_expansion,
)
from src.engine.strategy_manager import DecisionEngine
from src.engine.audit import generate_audit_summary
from src.engine.champion_challenger import ChampionChallengerSimulator
from src.engine.early_warning import EarlyWarningSystem, EWI_CATALOG
from src.engine.reporter import generate_pdf_audit_report, generate_excel_audit_workbook
from src.engine.stress_testing import (
    apply_macroeconomic_shock,
    run_scalability_benchmark,
    run_stress_scenario_comparison,
    MACRO_SCENARIOS,
)
from src.engine.explainability import (
    RiskExplainer,
    explain_decision,
    explain_portfolio,
)
from src.engine.raroc_ifrs9 import (
    FinancialParameters,
    RarocIfrs9Analyzer,
)
from src.engine.fraud_detection import (
    FraudParameters,
    FraudDetectionEngine,
    FRAUD_CATALOG,
)

__all__ = [
    "PolicyParameters",
    "REASON_CODES",
    "DECISION_NAMES",
    "ESTATUS_CUENTA",
    "DecisionEngine",
    "ChampionChallengerSimulator",
    "EarlyWarningSystem",
    "EWI_CATALOG",
    "generate_audit_summary",
    "generate_pdf_audit_report",
    "generate_excel_audit_workbook",
    "apply_macroeconomic_shock",
    "run_scalability_benchmark",
    "run_stress_scenario_comparison",
    "MACRO_SCENARIOS",
    "evaluate_rule_1_knockout",
    "evaluate_rule_2_contencion",
    "evaluate_rule_3_mitigacion",
    "evaluate_rule_4_expansion",
    "RiskExplainer",
    "explain_decision",
    "explain_portfolio",
    "FinancialParameters",
    "RarocIfrs9Analyzer",
    "FraudParameters",
    "FraudDetectionEngine",
    "FRAUD_CATALOG",
]
