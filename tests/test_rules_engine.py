"""
Batería de Pruebas Unitarias y de Regresión para el Motor de Decisiones.
Verifica cumplimiento estricto de la Sección 4 (Reglas de Negocio y Precedencia).
"""

import pytest
import pandas as pd
from src.schema.account_schema import validate_portfolio_df
from src.pipeline.feature_engineering import compute_behavioral_features
from src.engine.rules import PolicyParameters, REASON_CODES, DECISION_NAMES
from src.engine.strategy_manager import DecisionEngine
from src.engine.audit import generate_audit_summary


@pytest.fixture
def engine():
    return DecisionEngine(PolicyParameters())


def make_single_account_df(**kwargs):
    default_record = {
        "ID_CLIENTE": "CLI-10000001",
        "ID_CONTRATO": "ACC-5000000001",
        "LIMITE_CREDITO_ACTUAL": 50000.0,
        "SALDO_ACTUAL": 15000.0,
        "DIAS_ATRASO_M1": 0,
        "DIAS_ATRASO_M2": 0,
        "DIAS_ATRASO_M3": 0,
        "PAGOS_MINIMOS_CONSECUTIVOS": 0,
        "NUM_SOBREGIROS_U6M": 0,
        "SCORE_COMPORTAMENTAL": 680,
        "ANTIGUEDAD_CUENTA_MESES": 24,
        "FLAG_REESTRUCTURA_PREVIA": 0
    }
    default_record.update(kwargs)
    df = pd.DataFrame([default_record])
    df_clean, _ = validate_portfolio_df(df)
    return compute_behavioral_features(df_clean)


def test_rule_1_knockout_mora_90(engine):
    """Prueba Regla 1: Cliente con mora >= 90 días debe ser cancelado y enviado a cobranza."""
    df = make_single_account_df(DIAS_ATRASO_M1=90, SCORE_COMPORTAMENTAL=750)
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R1_KNOCKOUT"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 0.0
    assert result.iloc[0]["ESTATUS_RESULTANTE"] == "CANCELADA_POR_RIESGO"
    assert result.iloc[0]["CODIGO_RAZON"] == REASON_CODES["R1_KNOCKOUT"]
    assert result.iloc[0]["DELTA_EXPOSICION"] == -50000.0


def test_rule_1_knockout_reestructura_mora_30(engine):
    """Prueba Regla 1: Reestructura previa con atraso >= 30 días es Knock-out."""
    df = make_single_account_df(FLAG_REESTRUCTURA_PREVIA=1, DIAS_ATRASO_M1=30)
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R1_KNOCKOUT"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 0.0


def test_rule_2_contencion_roll_forward(engine):
    """Prueba Regla 2: Mora creciente M1 >= 30 y M1 > M2 suspende la tarjeta temporalmente."""
    df = make_single_account_df(DIAS_ATRASO_M1=35, DIAS_ATRASO_M2=15)
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R2_CONTENCION"]
    assert result.iloc[0]["ESTATUS_RESULTANTE"] == "SUSPENDIDA_TEMPORAL"
    assert result.iloc[0]["CODIGO_RAZON"] == REASON_CODES["R2_CONTENCION"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 50000.0


def test_rule_2_contencion_uso_critico_mora(engine):
    """Prueba Regla 2: Uso >= 95% y mora M1 >= 15 días congela la cuenta."""
    df = make_single_account_df(
        LIMITE_CREDITO_ACTUAL=20000.0,
        SALDO_ACTUAL=19200.0, # 96% de uso
        DIAS_ATRASO_M1=16,
        DIAS_ATRASO_M2=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R2_CONTENCION"]
    assert result.iloc[0]["ESTATUS_RESULTANTE"] == "SUSPENDIDA_TEMPORAL"


def test_rule_3_mitigacion_score_bajo_alto_uso(engine):
    """Prueba Regla 3: Score < 580 y uso >= 80% reduce la línea al 60% protegiendo saldo."""
    df = make_single_account_df(
        LIMITE_CREDITO_ACTUAL=50000.0,
        SALDO_ACTUAL=41000.0, # 82% uso
        SCORE_COMPORTAMENTAL=560,
        DIAS_ATRASO_M1=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R3_MITIGACION"]
    assert result.iloc[0]["ESTATUS_RESULTANTE"] == "ACTIVA_REDUCIDA"
    assert result.iloc[0]["CODIGO_RAZON"] == REASON_CODES["R3_MITIGACION"]
    # 50,000 * 0.60 = 30,000, pero saldo * 1.05 = 41,000 * 1.05 = 43,050
    # Por regla, nuevo límite = max(43,050, 30,000) = 43,050 para evitar sobregiro artificial
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 43050.0
    assert result.iloc[0]["DELTA_EXPOSICION"] < 0


def test_rule_3_mitigacion_minimos_consecutivos(engine):
    """Prueba Regla 3: Pagos mínimos >= 4 y Score < 620 detona reducción preventiva."""
    df = make_single_account_df(
        LIMITE_CREDITO_ACTUAL=30000.0,
        SALDO_ACTUAL=12000.0,
        PAGOS_MINIMOS_CONSECUTIVOS=5,
        SCORE_COMPORTAMENTAL=610,
        DIAS_ATRASO_M1=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R3_MITIGACION"]
    # 30,000 * 0.60 = 18,000; saldo * 1.05 = 12,600 -> toma 18,000
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 18000.0


def test_rule_4_expansion_prime(engine):
    """Prueba Regla 4: Cliente Prime excelente recibe incremento del 25%."""
    df = make_single_account_df(
        LIMITE_CREDITO_ACTUAL=40000.0,
        SALDO_ACTUAL=20000.0, # 50% uso
        SCORE_COMPORTAMENTAL=760,
        DIAS_ATRASO_M1=0,
        DIAS_ATRASO_M2=0,
        DIAS_ATRASO_M3=0,
        ANTIGUEDAD_CUENTA_MESES=18,
        NUM_SOBREGIROS_U6M=0,
        FLAG_REESTRUCTURA_PREVIA=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R4_EXPANSION"]
    assert result.iloc[0]["ESTATUS_RESULTANTE"] == "ACTIVA_PREMIUM"
    assert result.iloc[0]["CODIGO_RAZON"] == REASON_CODES["R4_EXPANSION"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 50000.0 # 40,000 * 1.25
    assert result.iloc[0]["DELTA_EXPOSICION"] == 10000.0


def test_rule_0_mantenimiento_regular(engine):
    """Prueba Residual: Cliente estándar conserva sus condiciones."""
    df = make_single_account_df(
        LIMITE_CREDITO_ACTUAL=30000.0,
        SALDO_ACTUAL=5000.0, # 16% uso (fuera de rango de expansión 40-75%)
        SCORE_COMPORTAMENTAL=680, # Fuera de prime (>= 720) y fuera de fatiga (< 580)
        DIAS_ATRASO_M1=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R0_MANTENIMIENTO"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 30000.0
    assert result.iloc[0]["DELTA_EXPOSICION"] == 0.0


def test_precedence_hierarchy_protection(engine):
    """
    CRÍTICO: Si un cliente tiene score Prime (800) pero cayó en mora de 95 días,
    la Regla 1 (Knock-out) DEBE prevalecer sobre la Regla 4 (Expansión).
    Jamás debe otorgarse un incremento a un cliente en default.
    """
    df = make_single_account_df(
        SCORE_COMPORTAMENTAL=820,
        LIMITE_CREDITO_ACTUAL=60000.0,
        SALDO_ACTUAL=30000.0, # 50% uso
        DIAS_ATRASO_M1=95,    # Mora severa!
        DIAS_ATRASO_M2=0,
        DIAS_ATRASO_M3=0,
        ANTIGUEDAD_CUENTA_MESES=36,
        NUM_SOBREGIROS_U6M=0
    )
    result = engine.process_portfolio(df)
    
    assert result.iloc[0]["DECISION_FINAL"] == DECISION_NAMES["R1_KNOCKOUT"]
    assert result.iloc[0]["NUEVO_LIMITE_CREDITO"] == 0.0
    assert result.iloc[0]["CODIGO_RAZON"] == REASON_CODES["R1_KNOCKOUT"]


def test_audit_summary_generation(engine):
    """Prueba que el resumen de auditoría calcule con precisión los deltas financieros."""
    df1 = make_single_account_df(SCORE_COMPORTAMENTAL=760, LIMITE_CREDITO_ACTUAL=40000.0, SALDO_ACTUAL=20000.0) # +10,000
    df2 = make_single_account_df(DIAS_ATRASO_M1=95, LIMITE_CREDITO_ACTUAL=50000.0, SALDO_ACTUAL=50000.0)         # -50,000
    df_combined = pd.concat([df1, df2], ignore_index=True)
    
    decisions = engine.process_portfolio(df_combined)
    audit = generate_audit_summary(decisions)
    
    assert audit["total_cuentas_procesadas"] == 2
    assert audit["metricas_financieras"]["limite_vigente_total_mxn"] == 90000.0
    assert audit["metricas_financieras"]["nuevo_limite_total_mxn"] == 50000.0
    assert audit["metricas_financieras"]["delta_exposicion_neta_mxn"] == -40000.0


def test_dynamic_matrix_sizing():
    """Prueba de la nueva Metodología: Matriz Bidimensional de Límites por Deciles."""
    params_matriz = PolicyParameters(habilitar_matriz_dinamica=True)
    engine_matriz = DecisionEngine(params_matriz)

    # Cliente Super Prime (Score >= 800) -> Factor +35%
    df_super_prime = make_single_account_df(
        SCORE_COMPORTAMENTAL=810, LIMITE_CREDITO_ACTUAL=100000.0, SALDO_ACTUAL=50000.0
    )
    res_sp = engine_matriz.process_portfolio(df_super_prime)
    assert res_sp.iloc[0]["NUEVO_LIMITE_CREDITO"] == 135000.0

    # Cliente Prime Estándar (Score 730) -> Factor +15%
    df_mid_prime = make_single_account_df(
        SCORE_COMPORTAMENTAL=730, LIMITE_CREDITO_ACTUAL=100000.0, SALDO_ACTUAL=50000.0
    )
    res_mp = engine_matriz.process_portfolio(df_mid_prime)
    assert res_mp.iloc[0]["NUEVO_LIMITE_CREDITO"] == 115000.0


def test_champion_challenger_simulation():
    """Prueba de la Metodología Champion vs Challenger (A/B Testing de Políticas)."""
    from src.engine.champion_challenger import ChampionChallengerSimulator

    p_champ = PolicyParameters(score_prime=720, dias_mora_default=90)
    p_chall = PolicyParameters(score_prime=750, dias_mora_default=60) # Política más conservadora

    sim = ChampionChallengerSimulator(p_champ, p_chall, split_ratio=0.50)

    # Crear muestra balanceada
    df_p = make_single_account_df(SCORE_COMPORTAMENTAL=730, LIMITE_CREDITO_ACTUAL=50000.0, SALDO_ACTUAL=25000.0)
    df_sample = pd.concat([df_p] * 10, ignore_index=True)

    df_res, kpis = sim.simulate_split(df_sample)

    assert "ESTRATEGIA_ASIGNADA" in df_res.columns
    assert kpis["muestras"]["cuentas_champion"] + kpis["muestras"]["cuentas_challenger"] == 10
    assert "tasas_champion" in kpis and "tasas_challenger" in kpis


def test_ews_individual_indicators():
    """Prueba unitaria de cada uno de los 4 Indicadores de Alerta Temprana (EWIs)."""
    from src.engine.early_warning import EarlyWarningSystem

    ews = EarlyWarningSystem(umbral_uso=85.0, min_pagos_minimos=2)

    # 1. Alerta por Uso Crítico (>= 85%)
    df_uso = make_single_account_df(LIMITE_CREDITO_ACTUAL=10000.0, SALDO_ACTUAL=9000.0) # 90%
    res_uso = ews.evaluate_portfolio(df_uso)
    assert res_uso.iloc[0]["FLAG_EWI_USO"] == 1

    # 2. Alerta por Pagos Mínimos Consecutivos (>= 2)
    df_min = make_single_account_df(PAGOS_MINIMOS_CONSECUTIVOS=3)
    res_min = ews.evaluate_portfolio(df_min)
    assert res_min.iloc[0]["FLAG_EWI_MINIMOS"] == 1

    # 3. Alerta por Mora Incipiente Creciente (M1 > 0, M1 < 30, M1 >= M2)
    df_mora = make_single_account_df(DIAS_ATRASO_M1=20, DIAS_ATRASO_M2=10)
    res_mora = ews.evaluate_portfolio(df_mora)
    assert res_mora.iloc[0]["FLAG_EWI_MORA_INCIPIENTE"] == 1

    # 4. Alerta por Vulnerabilidad (Sobregiro o Reestructura)
    df_sob = make_single_account_df(NUM_SOBREGIROS_U6M=1)
    res_sob = ews.evaluate_portfolio(df_sob)
    assert res_sob.iloc[0]["FLAG_EWI_VULNERABILIDAD"] == 1


def test_ews_risk_tiers_classification():
    """Prueba que la agregación de alertas asigne el semáforo y acción preventiva correcta."""
    from src.engine.early_warning import EarlyWarningSystem

    ews = EarlyWarningSystem()

    # Verde: 0 alertas
    df_verde = make_single_account_df(SALDO_ACTUAL=2000.0, LIMITE_CREDITO_ACTUAL=20000.0)
    res_verde = ews.evaluate_portfolio(df_verde)
    assert res_verde.iloc[0]["NIVEL_RIESGO_EWI"] == "VERDE_NORMAL"
    assert res_verde.iloc[0]["NUM_ALERTAS_EWI"] == 0

    # Amarillo: 1 alerta (sólo uso)
    df_amarillo = make_single_account_df(SALDO_ACTUAL=18000.0, LIMITE_CREDITO_ACTUAL=20000.0) # 90%
    res_amarillo = ews.evaluate_portfolio(df_amarillo)
    assert res_amarillo.iloc[0]["NIVEL_RIESGO_EWI"] == "AMARILLO_VIGILANCIA"
    assert res_amarillo.iloc[0]["NUM_ALERTAS_EWI"] == 1

    # Naranja: 2 alertas (uso + minimos)
    df_naranja = make_single_account_df(
        SALDO_ACTUAL=18000.0, LIMITE_CREDITO_ACTUAL=20000.0, PAGOS_MINIMOS_CONSECUTIVOS=2
    )
    res_naranja = ews.evaluate_portfolio(df_naranja)
    assert res_naranja.iloc[0]["NIVEL_RIESGO_EWI"] == "NARANJA_MODERADO"
    assert res_naranja.iloc[0]["ACCION_PREVENTIVA_EWI"] == "REDUCIR_LINEA_Y_RESTRINGIR_SOBREGIROS"

    # Rojo: 3 o más alertas (uso + minimos + sobregiro)
    df_rojo = make_single_account_df(
        SALDO_ACTUAL=18000.0, LIMITE_CREDITO_ACTUAL=20000.0, PAGOS_MINIMOS_CONSECUTIVOS=3, NUM_SOBREGIROS_U6M=1
    )
    res_rojo = ews.evaluate_portfolio(df_rojo)
    assert res_rojo.iloc[0]["NIVEL_RIESGO_EWI"] == "ROJO_CRITICO"
    assert res_rojo.iloc[0]["ACCION_PREVENTIVA_EWI"] == "BLOQUEO_PREVENTIVO_Y_CONTACTO_RETENCION"


def test_ews_summary_generation():
    """Prueba la generación de métricas y KPIs consolidados de Alertas Tempranas."""
    from src.engine.early_warning import EarlyWarningSystem

    ews = EarlyWarningSystem()
    df1 = make_single_account_df(SALDO_ACTUAL=2000.0, LIMITE_CREDITO_ACTUAL=20000.0) # Verde
    df2 = make_single_account_df(SALDO_ACTUAL=18000.0, LIMITE_CREDITO_ACTUAL=20000.0, PAGOS_MINIMOS_CONSECUTIVOS=3) # Naranja
    df_batch = pd.concat([df1, df2], ignore_index=True)

    evaluated = ews.evaluate_portfolio(df_batch)
    summary = ews.generate_ews_summary(evaluated)

    assert summary["total_cuentas"] == 2
    assert "distribucion_niveles" in summary
    assert summary["ocurrencias_indicadores"]["uso_critico"] == 1
    assert summary["porcentaje_en_riesgo_activo"] == 50.0


def test_pdf_report_generation(engine):
    """Prueba la generación automatizada de informes formales de auditoría en PDF."""
    from src.engine.early_warning import EarlyWarningSystem
    from src.engine.reporter import generate_pdf_audit_report

    df = make_single_account_df(SCORE_COMPORTAMENTAL=780, LIMITE_CREDITO_ACTUAL=40000.0, SALDO_ACTUAL=15000.0)
    df_dec = engine.process_portfolio(df)
    ews = EarlyWarningSystem()
    df_eval = ews.evaluate_portfolio(df_dec)
    audit = generate_audit_summary(df_eval)
    ews_sum = ews.generate_ews_summary(df_eval)

    pdf_bytes = generate_pdf_audit_report(df_eval, audit, ews_sum)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF-")


def test_excel_workbook_generation(engine):
    """Prueba la generación del libro contable multi-hoja estructurado en Excel (.xlsx)."""
    import io
    import openpyxl
    from src.engine.early_warning import EarlyWarningSystem
    from src.engine.reporter import generate_excel_audit_workbook

    df = make_single_account_df(SCORE_COMPORTAMENTAL=780, LIMITE_CREDITO_ACTUAL=40000.0, SALDO_ACTUAL=15000.0)
    df_dec = engine.process_portfolio(df)
    ews = EarlyWarningSystem()
    df_eval = ews.evaluate_portfolio(df_dec)
    audit = generate_audit_summary(df_eval)
    ews_sum = ews.generate_ews_summary(df_eval)

    xlsx_bytes = generate_excel_audit_workbook(df_eval, audit, ews_sum)

    assert isinstance(xlsx_bytes, bytes)
    assert len(xlsx_bytes) > 2000

    # Cargar el libro para verificar que OpenPyXL lo valida y contiene las 4 hojas esperadas
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes))
    expected_sheets = ["Resumen_Ejecutivo", "Alertas_Tempranas_EWS", "Cartera_Decidida", "Log_Auditoria"]
    assert wb.sheetnames == expected_sheets


def test_stress_testing_scalability_benchmark():
    """Prueba la suite de benchmark de escalabilidad masiva y métricas de latencia/throughput."""
    from src.engine.stress_testing import run_scalability_benchmark

    # Evaluar con lotes de prueba rápidos
    results = run_scalability_benchmark(batch_sizes=[250, 500], random_seed=42)

    assert len(results) == 2
    for r in results:
        assert "volumen_cuentas" in r
        assert "tiempo_total_seg" in r
        assert "throughput_ops_seg" in r
        assert "latencia_unitaria_us" in r
        assert "memoria_pico_mb" in r
        assert "desglose_etapas" in r
        assert r["throughput_ops_seg"] > 1000.0  # El motor procesa miles de contratos por segundo
        assert r["latencia_unitaria_us"] < 1000.0 # SLA estricto de latencia bancaria (< 1 milisegundo por contrato)


def test_macroeconomic_stress_scenarios():
    """Prueba el simulador de choques macroeconómicos de sensibilidad bajo IFRS 9 / Basilea."""
    from src.data_generator import generate_synthetic_portfolio
    from src.engine.stress_testing import apply_macroeconomic_shock, run_stress_scenario_comparison

    df_base = generate_synthetic_portfolio(200, random_seed=42)
    scenarios = run_stress_scenario_comparison(df_base, random_seed=42)

    assert "baseline" in scenarios
    assert "recesion" in scenarios
    assert "crisis" in scenarios

    # En crisis severa, el delta de exposición neta debe ser defensivo (menor al baseline)
    delta_base = scenarios["baseline"]["metricas_financieras"]["delta_exposicion_neta_mxn"]
    delta_crisis = scenarios["crisis"]["metricas_financieras"]["delta_exposicion_neta_mxn"]
    assert delta_crisis < delta_base

    # En crisis severa, el número de cancelaciones o bloqueos debe ser significativamente mayor
    bloqueos_base = scenarios["baseline"]["distribucion_decisiones"].get("BLOQUEO_TEMPORAL_LINEA", 0)
    bloqueos_crisis = scenarios["crisis"]["distribucion_decisiones"].get("BLOQUEO_TEMPORAL_LINEA", 0)
    assert bloqueos_crisis > bloqueos_base

    # En crisis severa, las alertas rojas de EWS aumentan
    rojo_base = scenarios["baseline"]["distribucion_ews"].get("ROJO_CRITICO", 0)
    rojo_crisis = scenarios["crisis"]["distribucion_ews"].get("ROJO_CRITICO", 0)
    assert rojo_crisis > rojo_base


def test_explainability_individual_adverse_account(engine):
    """Prueba la atribución local de factores (XAI) y derecho a la explicación en cuentas adversas."""
    from src.engine.explainability import RiskExplainer, explain_decision

    # Caso de mitigación preventiva por fatiga de pagos mínimos y sobreendeudamiento
    df = make_single_account_df(
        SCORE_COMPORTAMENTAL=570,
        PORC_USO_LINEA=88.0,
        SALDO_ACTUAL=44000.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        PAGOS_MINIMOS_CONSECUTIVOS=5,
        DIAS_ATRASO_M1=0
    )
    result = engine.process_portfolio(df)
    row = result.iloc[0]

    expl = explain_decision(row)

    assert "factor_principal" in expl
    assert "factor_secundario" in expl
    assert "pct_principal" in expl
    assert "attribution_shares" in expl
    assert "waterfall_data" in expl
    assert "explicacion_consumidor" in expl
    assert "ruta_rehabilitacion" in expl
    assert "base_regulatoria" in expl

    # Verificar que los pesos porcentuales sumen aproximadamente 100%
    shares = expl["attribution_shares"]
    total_share = sum(shares.values())
    assert abs(total_share - 100.0) < 0.5

    # Para este caso de R3 con score subprime, uso alto y 5 pagos mínimos, el factor principal debe ser relevante
    assert expl["pct_principal"] > 20.0
    assert "CNBV" in expl["base_regulatoria"]
    assert "MXN" in expl["ruta_rehabilitacion"]


def test_explainability_individual_prime_account(engine):
    """Prueba la atribución de mérito crediticio positivo en cuentas de expansión Prime."""
    from src.engine.explainability import explain_decision

    df = make_single_account_df(
        SCORE_COMPORTAMENTAL=780,
        PORC_USO_LINEA=55.0,
        SALDO_ACTUAL=27500.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        DIAS_ATRASO_M1=0,
        DIAS_ATRASO_M2=0,
        DIAS_ATRASO_M3=0,
        ANTIGUEDAD_CUENTA_MESES=36,
        NUM_SOBREGIROS_U6M=0,
        FLAG_REESTRUCTURA_PREVIA=0
    )
    result = engine.process_portfolio(df)
    row = result.iloc[0]

    assert row["REGLA_DISPARADA"] == "R4_EXPANSION"
    expl = explain_decision(row)

    assert expl["regla_disparada"] == "R4_EXPANSION"
    assert "Prime" in expl["factor_principal"] or "Historial" in expl["factor_principal"]
    assert len(expl["waterfall_data"]["labels"]) >= 4
    assert "ampliación proactiva" in expl["explicacion_consumidor"]


def test_explainability_portfolio_batch(engine):
    """Prueba el enriquecimiento masivo de la cartera con variables vectorizadas de XAI."""
    from src.data_generator import generate_synthetic_portfolio
    from src.engine.early_warning import EarlyWarningSystem
    from src.engine.explainability import explain_portfolio

    df_base = generate_synthetic_portfolio(100, random_seed=42)
    df_clean, _ = validate_portfolio_df(df_base)
    df_feat = compute_behavioral_features(df_clean)
    df_dec = engine.process_portfolio(df_feat)
    ews = EarlyWarningSystem()
    df_full = ews.evaluate_portfolio(df_dec)

    # Enriquecer con explicabilidad
    df_explained = explain_portfolio(df_full)

    expected_cols = [
        "FACTOR_PRINCIPAL_RIESGO",
        "FACTOR_SECUNDARIO_RIESGO",
        "PCT_CONTRIBUCION_PRINCIPAL",
        "ACCION_REHABILITACION_RECOMENDADA"
    ]
    for col in expected_cols:
        assert col in df_explained.columns
        assert df_explained[col].isnull().sum() == 0
        assert len(df_explained[col]) == 100


def test_raroc_ifrs9_individual_stages_and_el(engine):
    """Prueba cálculo actuarial IFRS 9 (PD, LGD, EAD, EL) y RAROC en cuentas sanas vs default."""
    from src.engine.raroc_ifrs9 import RarocIfrs9Analyzer

    analyzer = RarocIfrs9Analyzer()

    # Cuenta Prime sana -> Stage 1, baja PD, RAROC positivo
    df_prime = make_single_account_df(
        SCORE_COMPORTAMENTAL=780,
        PORC_USO_LINEA=55.0,
        SALDO_ACTUAL=27500.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        DIAS_ATRASO_M1=0,
        DIAS_ATRASO_M2=0,
        DIAS_ATRASO_M3=0,
        ANTIGUEDAD_CUENTA_MESES=36,
        NUM_SOBREGIROS_U6M=0,
        FLAG_REESTRUCTURA_PREVIA=0
    )
    res_prime = analyzer.evaluate_portfolio(engine.process_portfolio(df_prime))
    assert res_prime.iloc[0]["STAGE_IFRS9"] == "Stage 1 (Normal)"
    assert res_prime.iloc[0]["PD_12M_PCT"] < 5.0
    assert res_prime.iloc[0]["RAROC_PCT"] > 15.0
    assert res_prime.iloc[0]["DIAGNOSTICO_RAROC"] == "GENERA_VALOR (>=15%)"

    # Cuenta Default -> Stage 3, PD = 100%, ahorro en EAD/EL por cancelación
    df_default = make_single_account_df(
        DIAS_ATRASO_M1=95,
        SALDO_ACTUAL=20000.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        SCORE_COMPORTAMENTAL=420
    )
    res_def = analyzer.evaluate_portfolio(engine.process_portfolio(df_default))
    assert res_def.iloc[0]["STAGE_IFRS9"] == "Stage 3 (Default)"
    assert res_def.iloc[0]["PD_12M_PCT"] == 100.0
    assert res_def.iloc[0]["EAD_POST"] == 20000.0
    assert res_def.iloc[0]["AHORRO_PERDIDA_ESPERADA"] > 0.0
    assert res_def.iloc[0]["DIAGNOSTICO_RAROC"] == "DESTRUYE_VALOR (<0%)"


def test_raroc_ifrs9_portfolio_summary(engine):
    """Prueba la agregación financiera IFRS 9 y RAROC sobre una cartera completa."""
    from src.data_generator import generate_synthetic_portfolio
    from src.engine.early_warning import EarlyWarningSystem
    from src.engine.raroc_ifrs9 import RarocIfrs9Analyzer

    df_base = generate_synthetic_portfolio(200, random_seed=42)
    df_clean, _ = validate_portfolio_df(df_base)
    df_feat = compute_behavioral_features(df_clean)
    df_dec = engine.process_portfolio(df_feat)
    df_ews = EarlyWarningSystem().evaluate_portfolio(df_dec)

    analyzer = RarocIfrs9Analyzer()
    df_fin = analyzer.evaluate_portfolio(df_ews)
    summary = analyzer.generate_financial_summary(df_fin)

    assert summary["ead_actual_total_mxn"] > 0
    assert summary["perdida_esperada_post_mxn"] <= summary["perdida_esperada_actual_mxn"]
    assert summary["ahorro_perdida_esperada_mxn"] >= 0
    assert "Stage 1 (Normal)" in summary["distribucion_ifrs9"]
    assert "raroc_cartera_pct" in summary


def test_fraud_detection_individual_patterns(engine):
    """Prueba las reglas sintomáticas anti-fraude: Bust-Out, Velocidad, Ticket Spike y Geo ATO."""
    from src.engine.fraud_detection import FraudDetectionEngine

    fraud_engine = FraudDetectionEngine()

    # Caso 1: Fraude Bust-Out + Geo-Anomalía -> CRITICO_BLOQUEO_PREVENTIVO
    df_bust = make_single_account_df(
        ANTIGUEDAD_CUENTA_MESES=3,
        PORC_USO_LINEA=94.0,
        SALDO_ACTUAL=47000.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        NUM_SOBREGIROS_U6M=1
    )
    df_bust["TX_24H_COUNT"] = 15
    df_bust["RATIO_TICKET_ATIPICO"] = 4.5
    df_bust["FLAG_GEO_ANOMALIA"] = 1

    res_crit = fraud_engine.evaluate_portfolio(engine.process_portfolio(df_bust))
    assert res_crit.iloc[0]["FLAG_FRAUD_BUST_OUT"] == 1
    assert res_crit.iloc[0]["FLAG_FRAUD_VELOCIDAD"] == 1
    assert res_crit.iloc[0]["FLAG_FRAUD_TICKET_SPIKE"] == 1
    assert res_crit.iloc[0]["FLAG_FRAUD_GEO_ATO"] == 1
    assert res_crit.iloc[0]["NIVEL_ALERTA_FRAUDE"] == "CRITICO_BLOQUEO_PREVENTIVO"
    assert res_crit.iloc[0]["SCORE_RIESGO_FRAUDE"] >= 60.0

    # Caso 2: Cuenta limpia normal -> BAJO_NORMAL
    df_clean = make_single_account_df(
        ANTIGUEDAD_CUENTA_MESES=36,
        PORC_USO_LINEA=35.0,
        SALDO_ACTUAL=17500.0,
        LIMITE_CREDITO_ACTUAL=50000.0,
        NUM_SOBREGIROS_U6M=0
    )
    df_clean["TX_24H_COUNT"] = 2
    df_clean["RATIO_TICKET_ATIPICO"] = 1.0
    df_clean["FLAG_GEO_ANOMALIA"] = 0

    res_clean = fraud_engine.evaluate_portfolio(engine.process_portfolio(df_clean))
    assert res_clean.iloc[0]["NUM_FLAGS_FRAUDE"] == 0
    assert res_clean.iloc[0]["NIVEL_ALERTA_FRAUDE"] == "BAJO_NORMAL"


def test_fraud_detection_portfolio_summary(engine):
    """Prueba la evaluación masiva anti-fraude y el resumen ejecutivo de exposición protegida."""
    from src.data_generator import generate_synthetic_portfolio
    from src.engine.fraud_detection import FraudDetectionEngine

    df_base = generate_synthetic_portfolio(200, random_seed=42)
    df_clean, _ = validate_portfolio_df(df_base)
    df_feat = compute_behavioral_features(df_clean)
    df_dec = engine.process_portfolio(df_feat)

    fraud_engine = FraudDetectionEngine(random_seed=42)
    df_fraud = fraud_engine.evaluate_portfolio(df_dec)
    summary = fraud_engine.generate_fraud_summary(df_fraud)

    assert summary["total_cuentas"] == 200
    assert "distribucion_alertas" in summary
    assert "conteo_por_regla" in summary
    assert summary["exposicion_protegida_mxn"] >= 0.0


def test_end_to_end_enterprise_pipeline_all_modules(engine):
    """Prueba de integración total E2E conectando todos los módulos de las Semanas 1 a 8."""
    from src.data_generator import generate_synthetic_portfolio
    from src.engine.early_warning import EarlyWarningSystem
    from src.engine.explainability import RiskExplainer
    from src.engine.raroc_ifrs9 import RarocIfrs9Analyzer
    from src.engine.fraud_detection import FraudDetectionEngine
    from src.engine.reporter import generate_pdf_audit_report, generate_excel_audit_workbook

    df_raw = generate_synthetic_portfolio(150, random_seed=42)
    df_clean, _ = validate_portfolio_df(df_raw)
    df_feat = compute_behavioral_features(df_clean)
    df_dec = engine.process_portfolio(df_feat)

    ews = EarlyWarningSystem()
    df_ews = ews.evaluate_portfolio(df_dec)
    ews_sum = ews.generate_ews_summary(df_ews)

    df_xai = RiskExplainer().explain_portfolio(df_ews)
    df_fin = RarocIfrs9Analyzer().evaluate_portfolio(df_xai)
    df_full = FraudDetectionEngine(random_seed=42).evaluate_portfolio(df_fin)

    audit = generate_audit_summary(df_full)
    pdf_bytes = generate_pdf_audit_report(df_full, audit, ews_sum)
    xlsx_bytes = generate_excel_audit_workbook(df_full, audit, ews_sum)

    assert len(df_full) == 150
    for col in ["DECISION_FINAL", "NIVEL_RIESGO_EWI", "FACTOR_PRINCIPAL_RIESGO", "STAGE_IFRS9", "RAROC_PCT", "NIVEL_ALERTA_FRAUDE"]:
        assert col in df_full.columns
        assert df_full[col].isnull().sum() == 0
    assert len(pdf_bytes) > 5000
    assert len(xlsx_bytes) > 2000


def test_deployment_artifacts_exist():
    """Verifica la existencia y estructura mínima de los artefactos de despliegue Docker Enterprise."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent

    dockerfile = root / "Dockerfile"
    compose = root / "docker-compose.yml"
    dockerignore = root / ".dockerignore"
    reqs = root / "requirements.txt"

    assert dockerfile.exists()
    assert compose.exists()
    assert dockerignore.exists()
    assert reqs.exists()

    df_text = dockerfile.read_text(encoding="utf-8")
    assert "FROM python:3.11-slim" in df_text
    assert "USER appuser" in df_text
    assert "EXPOSE 8501" in df_text
    assert "HEALTHCHECK" in df_text








