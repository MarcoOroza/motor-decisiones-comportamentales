"""
Módulo de Reglas Sintomáticas Anti-Fraude Transaccional y Detección de Anomalías (Fraud Shield).
Identifica patrones de Fraude Bust-Out, Card Testing / Velocidad Transaccional,
Clonación (Salto Atípico de Ticket) y Robo de Cuenta (Account Takeover - ATO).

Autor: Marco Antonio Oroza Ortega
Proyecto: Motor de Decisiones Comportamentales - Residencia Profesional TESE Informática
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import numpy as np
import pandas as pd


@dataclass
class FraudParameters:
    """Umbrales configurables para reglas sintomáticas anti-fraude."""
    antiguedad_bust_out_meses: int = 6
    uso_bust_out_pct: float = 90.0
    max_tx_24h_normal: int = 12
    ratio_ticket_atipico_umbral: float = 3.5
    sobregiros_velocidad_umbral: int = 3
    score_critico_bloqueo: int = 60
    score_alto_2fa: int = 35


FRAUD_CATALOG = {
    "FLAG_FRAUD_BUST_OUT": "Fraude Bust-Out (Cuenta reciente con saturación agresiva >= 90%)",
    "FLAG_FRAUD_VELOCIDAD": "Velocidad Transaccional Anormal / Card Testing (>= 12 tx/24h o >= 3 sobregiros)",
    "FLAG_FRAUD_TICKET_SPIKE": "Salto Atípico de Ticket (>= 3.5x promedio histórico con alto uso)",
    "FLAG_FRAUD_GEO_ATO": "Sospecha Account Takeover (Geo-anomalía o cambio súbito sin mora previa)",
}


class FraudDetectionEngine:
    """
    Motor de Reglas Sintomáticas Anti-Fraude Transaccional.
    Opera de forma vectorizada complementando las decisiones de riesgo de crédito
    con controles preventivos de seguridad operativa y protección patrimonial.
    """

    def __init__(self, params: Optional[FraudParameters] = None, random_seed: int = 42):
        self.params = params or FraudParameters()
        self.random_seed = random_seed

    def _ensure_telemetry_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Si el archivo de entrada no incluye telemetría transaccional explícita,
        genera señales determinísticas y reproducibles calibradas con el perfil de riesgo.
        """
        n = len(df)
        rng = np.random.default_rng(self.random_seed)

        if "TX_24H_COUNT" not in df.columns:
            base_tx = rng.poisson(lam=3.2, size=n)
            # Cuentas con sobregiros o alto uso tienen mayor probabilidad de ráfagas
            boost = np.where(df["NUM_SOBREGIROS_U6M"] >= 2, rng.integers(4, 13, size=n), 0)
            df["TX_24H_COUNT"] = base_tx + boost

        if "RATIO_TICKET_ATIPICO" not in df.columns:
            base_ratio = rng.lognormal(mean=0.1, sigma=0.45, size=n)
            spike = np.where(
                (df["PORC_USO_LINEA"] >= 85.0) & (rng.random(n) < 0.18),
                rng.uniform(2.5, 5.2, size=n),
                0.0
            )
            df["RATIO_TICKET_ATIPICO"] = np.round(np.clip(base_ratio + spike, 0.2, 8.0), 2)

        if "FLAG_GEO_ANOMALIA" not in df.columns:
            # ~3.5% de probabilidad base de alerta geográfica, mayor si hay sobregiros
            prob_geo = np.where(df["NUM_SOBREGIROS_U6M"] >= 2, 0.14, 0.025)
            df["FLAG_GEO_ANOMALIA"] = (rng.random(n) < prob_geo).astype(int)

        return df

    def evaluate_portfolio(self, df_decisions: pd.DataFrame) -> pd.DataFrame:
        """
        Evalúa las 4 reglas sintomáticas anti-fraude sobre la cartera completa,
        calcula el Score de Riesgo de Fraude [0-100] y asigna la acción operativa de seguridad.
        """
        df = df_decisions.copy()
        n = len(df)
        if n == 0:
            return df

        p = self.params
        df = self._ensure_telemetry_features(df)

        # Regla F1: Fraude Bust-Out (Cuenta joven con saturación crítica o sobregiro temprano)
        flag_bust_out = (
            (df["ANTIGUEDAD_CUENTA_MESES"] <= p.antiguedad_bust_out_meses)
            & ((df["PORC_USO_LINEA"] >= p.uso_bust_out_pct) | (df["NUM_SOBREGIROS_U6M"] >= 1))
        )

        # Regla F2: Velocidad Transaccional / Card Testing
        flag_velocidad = (
            (df["TX_24H_COUNT"] >= p.max_tx_24h_normal)
            | (df["NUM_SOBREGIROS_U6M"] >= p.sobregiros_velocidad_umbral)
        )

        # Regla F3: Salto Atípico de Ticket (Clonación / Compra atípica)
        flag_ticket_spike = (
            (df["RATIO_TICKET_ATIPICO"] >= p.ratio_ticket_atipico_umbral)
            & (df["PORC_USO_LINEA"] >= 70.0)
        )

        # Regla F4: Account Takeover (Geo-anomalía o irrupción súbita sin mora histórica)
        flag_geo_ato = (
            (df["FLAG_GEO_ANOMALIA"] == 1)
            | (
                (df["DIAS_ATRASO_M2"] == 0)
                & (df["DIAS_ATRASO_M3"] == 0)
                & (df["PORC_USO_LINEA"] >= 85.0)
                & (df["NUM_SOBREGIROS_U6M"] >= 2)
            )
        )

        df["FLAG_FRAUD_BUST_OUT"] = flag_bust_out.astype(int)
        df["FLAG_FRAUD_VELOCIDAD"] = flag_velocidad.astype(int)
        df["FLAG_FRAUD_TICKET_SPIKE"] = flag_ticket_spike.astype(int)
        df["FLAG_FRAUD_GEO_ATO"] = flag_geo_ato.astype(int)

        df["NUM_FLAGS_FRAUDE"] = (
            df["FLAG_FRAUD_BUST_OUT"]
            + df["FLAG_FRAUD_VELOCIDAD"]
            + df["FLAG_FRAUD_TICKET_SPIKE"]
            + df["FLAG_FRAUD_GEO_ATO"]
        )

        # Score compuesto de riesgo de fraude [0 - 100]
        raw_score = (
            df["FLAG_FRAUD_BUST_OUT"] * 35.0
            + df["FLAG_FRAUD_VELOCIDAD"] * 25.0
            + df["FLAG_FRAUD_TICKET_SPIKE"] * 25.0
            + df["FLAG_FRAUD_GEO_ATO"] * 35.0
            + np.clip((df["RATIO_TICKET_ATIPICO"] - 1.5) * 4.0, 0.0, 15.0)
            + np.clip((df["TX_24H_COUNT"] - 6) * 2.0, 0.0, 10.0)
        )
        df["SCORE_RIESGO_FRAUDE"] = np.round(np.clip(raw_score, 0.0, 100.0), 1)

        # Nivel de Alerta Anti-Fraude
        cond_critico = (df["SCORE_RIESGO_FRAUDE"] >= p.score_critico_bloqueo) | (df["NUM_FLAGS_FRAUDE"] >= 2)
        cond_alto = (~cond_critico) & ((df["SCORE_RIESGO_FRAUDE"] >= p.score_alto_2fa) | (df["NUM_FLAGS_FRAUDE"] == 1))
        cond_moderado = (~cond_critico) & (~cond_alto) & (df["SCORE_RIESGO_FRAUDE"] >= 15.0)

        df["NIVEL_ALERTA_FRAUDE"] = np.select(
            [cond_critico, cond_alto, cond_moderado],
            ["CRITICO_BLOQUEO_PREVENTIVO", "ALTO_VERIFICACION_2FA", "MODERADO_MONITOREO"],
            default="BAJO_NORMAL"
        )

        df["ACCION_ANTIFRAUDE"] = np.select(
            [cond_critico, cond_alto, cond_moderado],
            [
                "BLOQUEO_INMEDIATO_PLASTICO_Y_LLAMADA_SEGURIDAD",
                "CHALLENGE_OTP_BIOMETRICO_Y_ALERTA_SMS",
                "MARCAR_SEGUIMIENTO_REGLA_SILENCIOSA",
            ],
            default="OPERACION_TRANSACCIONAL_NORMAL"
        )

        return df

    def generate_fraud_summary(self, df_fraud: pd.DataFrame) -> Dict[str, Any]:
        """Genera resumen ejecutivo de exposición protegida y distribución de alertas anti-fraude."""
        n = len(df_fraud)
        if n == 0:
            return {}

        nivel_dist = df_fraud["NIVEL_ALERTA_FRAUDE"].value_counts().to_dict()
        criticos = df_fraud[df_fraud["NIVEL_ALERTA_FRAUDE"] == "CRITICO_BLOQUEO_PREVENTIVO"]
        altos = df_fraud[df_fraud["NIVEL_ALERTA_FRAUDE"] == "ALTO_VERIFICACION_2FA"]

        exposicion_protegida = float(
            criticos["LIMITE_CREDITO_ACTUAL"].sum() + altos["LIMITE_CREDITO_ACTUAL"].sum()
        )

        return {
            "total_cuentas": n,
            "distribucion_alertas": nivel_dist,
            "cuentas_criticas": int(len(criticos)),
            "cuentas_altas_2fa": int(len(altos)),
            "tasa_alerta_activa_pct": round(((len(criticos) + len(altos)) / n) * 100.0, 2),
            "exposicion_protegida_mxn": round(exposicion_protegida, 2),
            "conteo_por_regla": {
                "BUST_OUT": int(df_fraud["FLAG_FRAUD_BUST_OUT"].sum()),
                "VELOCIDAD_TX": int(df_fraud["FLAG_FRAUD_VELOCIDAD"].sum()),
                "TICKET_SPIKE": int(df_fraud["FLAG_FRAUD_TICKET_SPIKE"].sum()),
                "GEO_ATO": int(df_fraud["FLAG_FRAUD_GEO_ATO"].sum()),
            },
            "score_fraude_promedio": round(float(df_fraud["SCORE_RIESGO_FRAUDE"].mean()), 2),
        }

