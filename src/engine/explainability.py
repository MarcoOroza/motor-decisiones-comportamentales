"""
Módulo de Explicabilidad Algorítmica y Atribución Local de Riesgo (Explainable AI - XAI).
Implementa la descomposición determinística de factores de decisión conforme a los lineamientos
de Basilea III/IV, GDPR (Art. 22 - Derecho a la Explicación) y la Circular Única de Bancos (CNBV).

Autor: Marco Antonio Oroza Ortega
Proyecto: Motor de Decisiones Comportamentales - Residencia Profesional TESE Informática
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from src.engine.rules import PolicyParameters


class RiskExplainer:
    """
    Motor de Explicabilidad y Atribución Local de Riesgo de Crédito.
    Descompone las decisiones del motor comportamental en factores causales normalizados,
    genera dictámenes en lenguaje natural para el consumidor y provee rutas de rehabilitación prescriptivas.
    """

    def __init__(self, params: Optional[PolicyParameters] = None):
        self.params = params or PolicyParameters()

    def explain_decision(self, account: pd.Series) -> Dict[str, Any]:
        """
        Calcula la atribución de factores locales y genera el expediente de explicabilidad
        individual para una cuenta crediticia.
        
        Retorna:
            Dict con:
                - regla_disparada
                - decision_final
                - codigo_razon
                - factor_principal
                - factor_secundario
                - pct_principal
                - attribution_shares: Dict[str, float] (pesos porcentuales que suman 100%)
                - waterfall_data: Dict con labels, values y measures para Plotly
                - explicacion_consumidor: Texto transparente en lenguaje ciudadano
                - ruta_rehabilitacion: Recomendación prescriptiva cuantitativa
                - base_regulatoria: Fundamento normativo (CNBV / Basilea)
        """
        regla = str(account.get("REGLA_DISPARADA", "R0_MANTENIMIENTO"))
        decision = str(account.get("DECISION_FINAL", "MANTENER_CONDICIONES_ACTUALES"))
        reason_code = str(account.get("CODIGO_RAZON", "RC_PERFIL_DENTRO_DE_TOLERANCIA_ESTANDAR"))
        
        score = float(account.get("SCORE_COMPORTAMENTAL", 650))
        uso_linea = float(account.get("PORC_USO_LINEA", 50.0))
        dias_m1 = int(account.get("DIAS_ATRASO_M1", 0))
        dias_m2 = int(account.get("DIAS_ATRASO_M2", 0))
        dias_m3 = int(account.get("DIAS_ATRASO_M3", 0))
        pagos_min = int(account.get("PAGOS_MINIMOS_CONSECUTIVOS", 0))
        sobregiros = int(account.get("NUM_SOBREGIROS_U6M", 0))
        reestructura = int(account.get("FLAG_REESTRUCTURA_PREVIA", 0))
        saldo_actual = float(account.get("SALDO_ACTUAL", 0.0))
        limite_actual = float(account.get("LIMITE_CREDITO_ACTUAL", 10000.0))
        nuevo_limite = float(account.get("NUEVO_LIMITE_CREDITO", limite_actual))

        # 1. Cálculo de pesos de estrés / mérito por factor
        if regla == "R4_EXPANSION":
            # Perfil Prime: Atribución de Mérito Positivo
            w_score = max(0.0, float(score - 700)) * 1.5
            w_mora = 80.0  # Puntualidad histórica impecable
            w_uso = 60.0   # Utilización balanceada en rango óptimo [40% - 75%]
            w_fidelidad = 40.0 # Cero sobregiros y estabilidad de cartera
            w_total = w_score + w_mora + w_uso + w_fidelidad

            pct_score = round((w_score / w_total) * 100.0, 1)
            pct_mora = round((w_mora / w_total) * 100.0, 1)
            pct_uso = round((w_uso / w_total) * 100.0, 1)
            pct_fidelidad = round(100.0 - (pct_score + pct_mora + pct_uso), 1)

            shares = {
                "Score Comportamental Prime": pct_score,
                "Historial de Cero Morosidad (M1-M3)": pct_mora,
                "Uso de Línea Balanceado (40%-75%)": pct_uso,
                "Solvencia Operativa y Cero Sobregiros": pct_fidelidad,
            }
            sorted_shares = sorted(shares.items(), key=lambda x: x[1], reverse=True)
            factor_principal = sorted_shares[0][0]
            factor_secundario = sorted_shares[1][0]
            pct_principal = sorted_shares[0][1]

            explicacion = (
                f"Su cuenta califica para una ampliación proactiva de su línea de crédito a "
                f"${nuevo_limite:,.2f} MXN gracias a su calificación crediticia sobresaliente ({score:.0f} pts) "
                f"y su puntualidad intachable durante el último trimestre, manteniendo un uso saludable ({uso_linea:.1f}%)."
            )
            rehabilitacion = (
                f"Para conservar este beneficio y acceder a futuros incrementos, continúe manteniendo su "
                f"utilización entre el 40% y el 75%, y liquidando al menos el pago para no generar intereses en cada corte."
            )

            # Waterfall de mérito crediticio
            wf_labels = ["Score Base (650)", "Bonificación Score Prime", "Puntualidad M1-M3", "Uso Saludable", "Calificación Neta"]
            wf_values = [650, round(score - 650, 1), 50.0, 30.0, 0] # total computed by plotly
            wf_measures = ["relative", "relative", "relative", "relative", "total"]

        else:
            # Perfil con Estrés / Mitigación / Contención / Knockout / Mantenimiento
            # Factor 1: Estrés por Morosidad y Roll-Forward
            w_mora = 0.0
            if dias_m1 >= self.params.dias_mora_default:
                w_mora = 120.0 + (dias_m1 - self.params.dias_mora_default) * 0.5
            elif dias_m1 >= self.params.dias_mora_contencion:
                w_mora = 75.0 + max(0, dias_m1 - dias_m2) * 1.5
            elif dias_m1 > 0:
                w_mora = 25.0 + (dias_m1 / 30.0) * 20.0

            # Factor 2: Estrés por Sobregiro y Saturación de Línea
            w_uso = 0.0
            if uso_linea >= self.params.uso_linea_critico:
                w_uso = 90.0 + (uso_linea - self.params.uso_linea_critico) * 2.0
            elif uso_linea >= self.params.uso_linea_fatiga:
                w_uso = 50.0 + (uso_linea - self.params.uso_linea_fatiga) * 2.0
            elif uso_linea > 75.0:
                w_uso = (uso_linea - 75.0) * 1.5

            # Factor 3: Déficit de Score Comportamental
            w_score = 0.0
            if score < self.params.score_subprime:
                w_score = 80.0 + (self.params.score_subprime - score) * 0.3
            elif score < self.params.score_minimos:
                w_score = 45.0 + (self.params.score_minimos - score) * 0.2
            elif score < 680:
                w_score = (680 - score) * 0.1

            # Factor 4: Fatiga de Pagos Mínimos (Debt Treadmill)
            w_pagos_min = 0.0
            if pagos_min >= self.params.minimos_consecutivos_alerta:
                w_pagos_min = 60.0 + (pagos_min - self.params.minimos_consecutivos_alerta) * 10.0
            elif pagos_min >= 2:
                w_pagos_min = pagos_min * 12.0

            # Factor 5: Sobregiros Operativos y Reestructuras Previas
            w_riesgo_estructural = (sobregiros * 25.0) + (reestructura * 70.0)

            total_stress = w_mora + w_uso + w_score + w_pagos_min + w_riesgo_estructural

            if total_stress <= 0:
                # Perfil estándar sin estrés
                shares = {
                    "Morosidad y Roll-Forward": 0.0,
                    "Saturación de Línea de Crédito": 0.0,
                    "Déficit de Score Comportamental": 0.0,
                    "Fatiga de Pagos Mínimos Consecutivos": 0.0,
                    "Sobregiros o Reestructura Previa": 0.0,
                }
                factor_principal = "Perfil dentro de Tolerancia Estándar"
                factor_secundario = "Sin alertas de riesgo vigentes"
                pct_principal = 100.0
            else:
                pct_mora = round((w_mora / total_stress) * 100.0, 1)
                pct_uso = round((w_uso / total_stress) * 100.0, 1)
                pct_score = round((w_score / total_stress) * 100.0, 1)
                pct_pagos = round((w_pagos_min / total_stress) * 100.0, 1)
                # El restante asegura suma exacta de 100%
                pct_estructural = round(100.0 - (pct_mora + pct_uso + pct_score + pct_pagos), 1)

                shares = {
                    "Morosidad y Roll-Forward": pct_mora,
                    "Saturación de Línea de Crédito": pct_uso,
                    "Déficit de Score Comportamental": pct_score,
                    "Fatiga de Pagos Mínimos Consecutivos": pct_pagos,
                    "Sobregiros o Reestructura Previa": pct_estructural,
                }
                sorted_shares = sorted(shares.items(), key=lambda x: x[1], reverse=True)
                factor_principal = sorted_shares[0][0]
                factor_secundario = sorted_shares[1][0] if sorted_shares[1][1] > 0 else "N/A - Causa Monocausal"
                pct_principal = sorted_shares[0][1]

            # Redacción transparente y prescripción según la severidad de la regla
            if regla == "R1_KNOCKOUT":
                explicacion = (
                    f"Su línea de crédito ha sido cancelada definitivamente debido a un retraso de pago crítico "
                    f"de {dias_m1} días (umbral IFRS 9: 90 días) o antecedente de reestructura con mora vigente. "
                    f"La cuenta ha sido transferida a la división de cobranza especializada."
                )
                rehabilitacion = (
                    f"Liquidar el saldo insoluto exigible de ${saldo_actual:,.2f} MXN mediante convenio formal de pago "
                    f"para detener intereses moratorios y sanear la nota negativa ante Buró de Crédito."
                )
            elif regla == "R2_CONTENCION":
                explicacion = (
                    f"Se ha colocado una suspensión preventiva en su tarjeta debido a un deterioro acelerado "
                    f"en sus pagos ({dias_m1} días de atraso frente a {dias_m2} el mes anterior) o a una utilización crítica "
                    f"del {uso_linea:.1f}% combinada con mora."
                )
                monto_saneamiento = max(0.0, saldo_actual - (limite_actual * 0.75))
                rehabilitacion = (
                    f"Abonar de inmediato el pago mínimo vencido y realizar un aporte de al menos ${monto_saneamiento:,.2f} MXN "
                    f"para reducir la utilización al 75% o menos, lo cual habilitará la reactivación automática de su plástico."
                )
            elif regla == "R3_MITIGACION":
                explicacion = (
                    f"Su límite de crédito fue ajustado preventivamente de ${limite_actual:,.2f} a ${nuevo_limite:,.2f} MXN. "
                    f"Esta medida responde a indicios de sobreendeudamiento: utilización elevada ({uso_linea:.1f}%), "
                    f"{pagos_min} ciclos consecutivos cubriendo únicamente el pago mínimo o disminución del score a {score:.0f} pts."
                )
                monto_amortizacion = max(0.0, saldo_actual - (limite_actual * 0.65))
                rehabilitacion = (
                    f"Amortizar al menos ${monto_amortizacion:,.2f} MXN del saldo insoluto y liquidar el saldo total "
                    f"durante los próximos 2 ciclos de facturación consecutivos para restituir su capacidad de endeudamiento."
                )
            else: # R0_MANTENIMIENTO
                explicacion = (
                    f"Su cuenta se mantiene en condiciones estándar vigentes. Su utilización es del {uso_linea:.1f}% con "
                    f"un score de {score:.0f} pts y {dias_m1} días de retraso. No cumple aún los requisitos para ampliación de línea."
                )
                rehabilitacion = (
                    f"Para calificar a un aumento de línea en la próxima revisión: mantenga su utilización entre 40% y 75%, "
                    f"evite atrasos mayores a 0 días y procure elevar su score por encima de los 720 puntos FICO."
                )

            # Waterfall de penalización de riesgo
            impacto_mora = -round(w_mora * 0.4, 1)
            impacto_uso = -round(w_uso * 0.35, 1)
            impacto_score = -round(w_score * 0.25, 1)
            impacto_minimos = -round(w_pagos_min * 0.3, 1)
            impacto_estructural = -round(w_riesgo_estructural * 0.3, 1)

            wf_labels = [
                "Capacidad Teórica (100)",
                "Penalización Mora",
                "Estrés Uso Línea",
                "Déficit Score FICO",
                "Fatiga Pagos Mínimos",
                "Sobregiros/Reest.",
                "Puntaje de Solvencia Neta"
            ]
            wf_values = [
                100.0,
                impacto_mora,
                impacto_uso,
                impacto_score,
                impacto_minimos,
                impacto_estructural,
                0 # Total computado automáticamente
            ]
            wf_measures = ["relative", "relative", "relative", "relative", "relative", "relative", "total"]

        base_regulatoria = (
            "Artículo 65 de la Circular Única de Bancos (CNBV) / Basilea III Pilar 2 (Supervisory Review) / "
            "Ley para la Transparencia y Ordenamiento de los Servicios Financieros (LTOSF - Transparencia de Algoritmos)."
        )

        return {
            "id_cliente": account.get("ID_CLIENTE", "N/A"),
            "id_contrato": account.get("ID_CONTRATO", "N/A"),
            "regla_disparada": regla,
            "decision_final": decision,
            "codigo_razon": reason_code,
            "factor_principal": factor_principal,
            "factor_secundario": factor_secundario,
            "pct_principal": pct_principal,
            "attribution_shares": shares,
            "waterfall_data": {
                "labels": wf_labels,
                "values": wf_values,
                "measures": wf_measures
            },
            "explicacion_consumidor": explicacion,
            "ruta_rehabilitacion": rehabilitacion,
            "base_regulatoria": base_regulatoria
        }

    def explain_portfolio(self, df_decisions: pd.DataFrame) -> pd.DataFrame:
        """
        Enriquece la cartera completa con variables vectorizadas de explicabilidad local (XAI),
        permitiendo analítica agregada y reporteo regulatorio masivo.
        """
        df_out = df_decisions.copy()
        n = len(df_out)
        if n == 0:
            df_out["FACTOR_PRINCIPAL_RIESGO"] = []
            df_out["FACTOR_SECUNDARIO_RIESGO"] = []
            df_out["PCT_CONTRIBUCION_PRINCIPAL"] = []
            df_out["ACCION_REHABILITACION_RECOMENDADA"] = []
            return df_out

        factores_p = []
        factores_s = []
        pcts_p = []
        acciones = []

        # Procesamiento eficiente fila por fila
        for _, row in df_out.iterrows():
            exp = self.explain_decision(row)
            factores_p.append(exp["factor_principal"])
            factores_s.append(exp["factor_secundario"])
            pcts_p.append(exp["pct_principal"])
            acciones.append(exp["ruta_rehabilitacion"])

        df_out["FACTOR_PRINCIPAL_RIESGO"] = factores_p
        df_out["FACTOR_SECUNDARIO_RIESGO"] = factores_s
        df_out["PCT_CONTRIBUCION_PRINCIPAL"] = pcts_p
        df_out["ACCION_REHABILITACION_RECOMENDADA"] = acciones

        return df_out


def explain_decision(account_series: pd.Series, params: Optional[PolicyParameters] = None) -> Dict[str, Any]:
    """Función de conveniencia para explicar una decisión individual."""
    explainer = RiskExplainer(params)
    return explainer.explain_decision(account_series)


def explain_portfolio(df_decisions: pd.DataFrame, params: Optional[PolicyParameters] = None) -> pd.DataFrame:
    """Función de conveniencia para enriquecer una cartera completa con explicabilidad."""
    explainer = RiskExplainer(params)
    return explainer.explain_portfolio(df_decisions)

