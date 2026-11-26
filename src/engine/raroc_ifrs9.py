"""
Módulo de Optimización Financiera, Pérdida Esperada (IFRS 9) y Rentabilidad Ajustada por Riesgo (RAROC).
Calcula Probabilidad de Incumplimiento (PD), Severidad de Pérdida (LGD), Exposición al Default (EAD),
Clasificación de Etapas IFRS 9 (Stage 1, 2 y 3), Pérdida Esperada (EL) Pre/Post-Decisión y RAROC.

Autor: Marco Antonio Oroza Ortega
Proyecto: Motor de Decisiones Comportamentales - Residencia Profesional TESE Informática
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import numpy as np
import pandas as pd


@dataclass
class FinancialParameters:
    """Parámetros financieros, actuariales y de capital regulatorio (Basilea III / IFRS 9)."""
    tasa_interes_anual: float = 0.38          # 38% tasa activa promedio tarjeta de crédito
    costo_fondeo_anual: float = 0.095         # 9.5% costo de captación / TIIE
    costo_operativo_anual: float = 450.0      # $450 MXN costo anual de administración por cuenta
    ccf_no_dispuesto: float = 0.50            # Credit Conversion Factor (50% sobre línea disponible)
    lgd_base: float = 0.75                    # 75% Loss Given Default base en consumo sin garantía
    capital_regulatorio_pct: float = 0.105    # 10.5% ICAP / Capital Regulatorio Basilea III sobre EAD
    hurdle_rate_raroc: float = 15.0           # 15.0% RAROC mínimo institucional (Hurdle Rate)


class RarocIfrs9Analyzer:
    """
    Motor Actuarial y Financiero IFRS 9 + RAROC.
    Evalúa el impacto económico de las decisiones comportamentales sobre las reservas de pérdida esperada
    y la creación de valor económico ajustado por riesgo de capital.
    """

    def __init__(self, fin_params: Optional[FinancialParameters] = None):
        self.fin_params = fin_params or FinancialParameters()

    def evaluate_portfolio(self, df_decisions: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula de manera 100% vectorizada las métricas IFRS 9 (PD, LGD, EAD, EL, Stage)
        y Rentabilidad Ajustada por Riesgo (RAROC) sobre toda la cartera decidida.
        """
        df = df_decisions.copy()
        n = len(df)
        if n == 0:
            return df

        p = self.fin_params

        # 1. Probabilidad de Incumplimiento a 12 meses (PD_12M) mediante modelo logístico calibrado
        score = df["SCORE_COMPORTAMENTAL"].astype(float)
        mora_m1 = df["DIAS_ATRASO_M1"].astype(float)
        uso = df["PORC_USO_LINEA"].astype(float)
        pagos_min = df["PAGOS_MINIMOS_CONSECUTIVOS"].astype(float)
        reest = df["FLAG_REESTRUCTURA_PREVIA"].astype(float)

        logit = (
            -1.5
            - 0.015 * (score - 580.0)
            + 0.040 * mora_m1
            + 0.800 * np.maximum(0.0, (uso - 75.0) / 25.0)
            + 0.150 * np.minimum(6.0, pagos_min)
            + 0.750 * reest
        )
        # Función sigmoide estable numéricamente
        logit_clipped = np.clip(logit, -20.0, 20.0)
        pd_12m = 1.0 / (1.0 + np.exp(-logit_clipped))
        pd_12m = np.clip(pd_12m, 0.003, 0.98)

        # Cuentas en default regulatorio (M1 >= 90 o Knock-out) tienen PD = 100%
        is_default = (mora_m1 >= 90.0) | (df["REGLA_DISPARADA"] == "R1_KNOCKOUT")
        pd_12m = np.where(is_default, 1.0, pd_12m)
        df["PD_12M_PCT"] = np.round(pd_12m * 100.0, 2)

        # 2. Severidad de la Pérdida (LGD)
        lgd = np.clip(p.lgd_base + (0.10 * reest), 0.45, 0.95)
        df["LGD_PCT"] = np.round(lgd * 100.0, 2)

        # 3. Clasificación de Etapas IFRS 9 (Stage 1, Stage 2 SICR, Stage 3 Default)
        ews_riesgo = df["NIVEL_RIESGO_EWI"] if "NIVEL_RIESGO_EWI" in df.columns else pd.Series(["VERDE_NORMAL"] * n, index=df.index)
        is_stage_3 = is_default
        is_stage_2 = (~is_stage_3) & (
            (mora_m1 >= 30.0)
            | ews_riesgo.isin(["ROJO_CRITICO", "NARANJA_MODERADO"])
            | (pd_12m >= 0.15)
        )
        df["STAGE_IFRS9"] = np.select(
            [is_stage_3, is_stage_2],
            ["Stage 3 (Default)", "Stage 2 (SICR)"],
            default="Stage 1 (Normal)"
        )

        # 4. Exposición al Momento del Incumplimiento (EAD) Pre-Decisión y Post-Decisión
        saldo = df["SALDO_ACTUAL"].astype(float)
        lim_actual = df["LIMITE_CREDITO_ACTUAL"].astype(float)
        lim_nuevo = df["NUEVO_LIMITE_CREDITO"].astype(float)

        ead_actual = saldo + p.ccf_no_dispuesto * np.maximum(0.0, lim_actual - saldo)

        # Si la cuenta fue cancelada (R1) o bloqueada (R2), se corta el acceso a la línea no dispuesta
        sin_disponible = df["REGLA_DISPARADA"].isin(["R1_KNOCKOUT", "R2_CONTENCION"])
        ead_post = np.where(
            sin_disponible,
            saldo,
            saldo + p.ccf_no_dispuesto * np.maximum(0.0, lim_nuevo - saldo)
        )
        df["EAD_ACTUAL"] = np.round(ead_actual, 2)
        df["EAD_POST"] = np.round(ead_post, 2)

        # 5. Pérdida Esperada (EL = PD * LGD * EAD) Pre-Decisión y Post-Decisión
        el_actual = pd_12m * lgd * ead_actual
        el_post = pd_12m * lgd * ead_post
        df["PERDIDA_ESPERADA_ACTUAL"] = np.round(el_actual, 2)
        df["PERDIDA_ESPERADA_POST"] = np.round(el_post, 2)
        df["AHORRO_PERDIDA_ESPERADA"] = np.round(el_actual - el_post, 2)

        # 6. Rentabilidad Ajustada por Riesgo sobre Capital (RAROC)
        ingreso_financiero = saldo * (1.0 - pd_12m) * p.tasa_interes_anual
        costo_fondeo = saldo * p.costo_fondeo_anual
        retorno_neto_riesgo = ingreso_financiero - costo_fondeo - p.costo_operativo_anual - el_post

        capital_economico = np.maximum(500.0, ead_post * p.capital_regulatorio_pct)
        raroc_pct = (retorno_neto_riesgo / capital_economico) * 100.0

        df["RETORNO_NETO_RIESGO"] = np.round(retorno_neto_riesgo, 2)
        df["CAPITAL_REGULATORIO"] = np.round(capital_economico, 2)
        df["RAROC_PCT"] = np.round(raroc_pct, 2)

        df["DIAGNOSTICO_RAROC"] = np.select(
            [raroc_pct >= p.hurdle_rate_raroc, raroc_pct >= 0.0],
            ["GENERA_VALOR (>=15%)", "MARGINAL (0%-15%)"],
            default="DESTRUYE_VALOR (<0%)"
        )

        return df

    def generate_financial_summary(self, df_financial: pd.DataFrame) -> Dict[str, Any]:
        """Consolida los KPIs financieros, actuariales IFRS 9 y RAROC de toda la cartera."""
        if len(df_financial) == 0:
            return {}

        ead_actual_tot = float(df_financial["EAD_ACTUAL"].sum())
        ead_post_tot = float(df_financial["EAD_POST"].sum())
        el_actual_tot = float(df_financial["PERDIDA_ESPERADA_ACTUAL"].sum())
        el_post_tot = float(df_financial["PERDIDA_ESPERADA_POST"].sum())
        ahorro_el_tot = float(df_financial["AHORRO_PERDIDA_ESPERADA"].sum())
        retorno_neto_tot = float(df_financial["RETORNO_NETO_RIESGO"].sum())
        capital_tot = float(df_financial["CAPITAL_REGULATORIO"].sum())

        raroc_cartera = (retorno_neto_tot / capital_tot * 100.0) if capital_tot > 0 else 0.0
        pd_promedio = float(df_financial["PD_12M_PCT"].mean())

        stage_dist = df_financial["STAGE_IFRS9"].value_counts().to_dict()
        raroc_dist = df_financial["DIAGNOSTICO_RAROC"].value_counts().to_dict()

        return {
            "ead_actual_total_mxn": round(ead_actual_tot, 2),
            "ead_post_total_mxn": round(ead_post_tot, 2),
            "perdida_esperada_actual_mxn": round(el_actual_tot, 2),
            "perdida_esperada_post_mxn": round(el_post_tot, 2),
            "ahorro_perdida_esperada_mxn": round(ahorro_el_tot, 2),
            "retorno_neto_riesgo_mxn": round(retorno_neto_tot, 2),
            "capital_regulatorio_total_mxn": round(capital_tot, 2),
            "raroc_cartera_pct": round(raroc_cartera, 2),
            "pd_promedio_pct": round(pd_promedio, 2),
            "distribucion_ifrs9": stage_dist,
            "distribucion_raroc": raroc_dist,
        }

