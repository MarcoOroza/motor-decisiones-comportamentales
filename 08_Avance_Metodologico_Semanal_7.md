# REPORTE DE AVANCE METODOLÓGICO SEMANAL — SEMANA 7
## Proyecto de Residencia Profesional: Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito (Arquitectura Basada en Experian PowerCurve Strategy Management)

---

### DATOS GENERALES DEL PROYECTO Y RESIDENTE
* **Institución Educativa:** Tecnológico de Estudios Superiores de Ecatepec (TESE)
* **División Académica:** División de Ingeniería en Sistemas Computacionales e Informática
* **Nombre del Residente:** Marco Antonio Oroza Ortega
* **Número de Control / Matrícula:** 202110254
* **Programa Académico:** Ingeniería Informática
* **Periodo de Reporte:** Semana 7 (Fase Enterprise / Evaluación 3er Parcial) — Noviembre de 2026
* **Repositorio de Código (GitHub):** [MarcoOroza/motor-decisiones-comportamentales](https://github.com/MarcoOroza/motor-decisiones-comportamentales)
* **Despliegue Productivo en la Nube (Streamlit Cloud):** [https://motor-decisiones-marco.streamlit.app](https://motor-decisiones-marco.streamlit.app)
* **Versión del Sistema Alcanzada:** `v4.5.0` (Módulo de Escudo Anti-Fraude Transaccional y Detección de Anomalías Sintomáticas)

---

## 0. GUÍA RÁPIDA DE COMPRENSIÓN DEL PROYECTO (PARA LECTORES SIN CONTEXTO PREVIO)

> [!NOTE]
> **Propósito de esta sección:** Esta guía introductoria permite que cualquier docente, evaluador o lector externo sin conocimientos técnicos o financieros previos comprenda de forma rápida y sencilla qué hace el proyecto completo y qué nueva capacidad de seguridad se agregó durante la **Semana 7**.

```
                              EL FLUJO DEL MOTOR EN UN VISTAZO
                              
 ┌──────────────────────┐      ┌─────────────────────────┐      ┌────────────────────────┐
 │   2,500 CLIENTES     │      │   MOTOR AUTOMATIZADO    │      │  DECISIONES + ESCUDO   │
 │ (Tarjetas de Crédito)│ ───► │ Reglas + EWS + XAI      │ ───► │ Límites, Ahorro EL y   │
 │ Saldo, Pagos, Mora   │      │ + IFRS9/RAROC + Fraude  │      │ Bloqueo Anti-Fraude    │
 └──────────────────────┘      └─────────────────────────┘      └────────────────────────┘
```

### 0.1 ¿Qué problema resuelve este proyecto en el mundo real?
En los bancos, administrar mes con mes a miles de tarjetahabientes (decidir a quién subirle el límite, a quién recortárselo, a quién bloquearle la tarjeta o a quién enviarlo a cobranza) se hacía tradicionalmente en enormes hojas de cálculo manuales en Excel. Eso generaba errores humanos, lentitud de días y falta de justificación ante el cliente y las autoridades regulatorias.

**La solución desarrollada:** Este proyecto es un **software automatizado y auditable en Python** que evalúa miles de contratos en menos de 2 segundos usando reglas matemáticas estrictas, detecta riesgos con anticipación, explica en lenguaje claro el porqué de cada decisión, mide la rentabilidad financiera (IFRS 9 / RAROC) y, desde esta semana, actúa como un **escudo de seguridad contra fraudes y clonación de tarjetas**.

---

### 0.2 La Analogía Médica: ¿Cómo funciona el sistema?
El sistema opera igual que un **Chequeo Médico Preventivo Automatizado**:
* **El Cliente es el Paciente** que acude a revisión.
* **Sus datos bancarios son los Signos Vitales:** el porcentaje de uso de la tarjeta es la *presión arterial*; los días de atraso son la *fiebre*; el Score FICO (300 a 850) es su *historial clínico*.
* **El Motor de Crédito es el Médico Especialista:** asigna 1 de **5 tratamientos** (Cancelación, Bloqueo por mora, Reducción de límite, Aumento de límite o Mantenimiento).

---

### 0.3 ¿Qué se agregó específicamente en la Semana 7? (El "Sistema Inmunológico" contra Fraude)
Hasta la semana pasada, el motor evaluaba si un cliente **quería y podía pagar** (riesgo de crédito). Sin embargo, en el mundo bancario existe otro peligro urgente: **¿y si quien está usando la tarjeta ni siquiera es el cliente, sino un defraudador que la clonó o robó su cuenta?**

Siguiendo la analogía médica, en la **Semana 7** le instalamos al sistema su **Sistema Inmunológico (Escudo Anti-Fraude)**, capaz de detectar 4 "ataques" típicos en segundos:
1. **Fraude *Bust-Out* ("Sacar tarjeta y desaparecer"):** Un cliente recién llegado ($\le 6$ meses) que llena de golpe más del 90% de su tarjeta.
2. **Ráfaga de Compras (*Card Testing* / Velocidad):** Alguien probando una tarjeta robada haciendo 12 o más compras en un solo día.
3. **Salto Atípico de Compra (Clonación):** Un cliente que normalmente gasta \$1,000 pesos y de repente hace una compra 3.5 veces mayor a lo habitual dejando la tarjeta casi llena.
4. **Robo de Cuenta (*Account Takeover* / Geo-Anomalía):** Compras simultáneas en ubicaciones geográficas incompatibles o un vaciado súbito en un cliente que siempre había sido puntual.

Cuando detecta estos síntomas, el sistema lanza una alerta automática: **bloquea el plástico al instante** (si es crítico) o **exige verificación biométrica / código SMS (2FA)** antes de que vacíen la línea de crédito.

---

## 1. INTRODUCCIÓN Y OBJETIVOS DE LA SEMANA 7

Mientras que la gestión de riesgo de crédito tradicional (*Behavioral Scoring & Strategy Management*) opera en horizontes mensuales y evalúa la solvencia del titular legítimo, el **riesgo de fraude transaccional** ocurre en ventanas de horas o minutos y compromete la integridad operativa de la cartera. La convergencia entre el riesgo de crédito y la prevención de fraudes (*FRAML / Enterprise Fraud & Risk Convergence*) es una de las capacidades más demandadas en las arquitecturas bancarias contemporáneas.

Durante la **Semana 7**, se diseñó, codificó, integró y validó el módulo **`src/engine/fraud_detection.py`**, alcanzando los siguientes objetivos:
1. Definir formalmente **4 reglas sintomáticas anti-fraude** (`Bust-Out`, `Velocidad Transaccional`, `Salto Atípico de Ticket` y `Account Takeover / Geo-Anomalía`).
2. Implementar un generador determinístico y reproducible de telemetría transaccional (`TX_24H_COUNT`, `RATIO_TICKET_ATIPICO`, `FLAG_GEO_ANOMALIA`) cuando el archivo de entrada no cuente con registros de autorización en línea.
3. Formular un **Score Compuesto de Riesgo de Fraude $[0, 100]$** y clasificar automáticamente las cuentas en cuatro niveles de severidad operativa.
4. Integrar una nueva **Pestaña 9 ("🛡️ Escudo Anti-Fraude")** en el dashboard de Streamlit con calibración interactiva de umbrales y cola prioritaria de casos críticos.
5. Ampliar la suite de pruebas automatizadas en Pytest a **26 pruebas unitarias (100% exitosas)**.

---

## 2. MARCO METODOLÓGICO: REGLAS SINTOMÁTICAS Y SCORE ANTI-FRAUDE

### 2.1 Formalización de las 4 Reglas Sintomáticas (`FRAUD_CATALOG`)
Para cada cuenta $i$, el motor evalúa de manera vectorizada las siguientes condiciones de anomalía:

1. **Regla $F_1$ — Fraude *Bust-Out* (`FLAG_FRAUD_BUST_OUT`):**
   $$F_{1,i} = \mathbb{I}\Big( \text{Antigüedad}_i \le 6\text{ meses} \;\land\; \big(U_i \ge 90.0\% \;\lor\; OV_i \ge 1\big) \Big)$$
   *Captura perfiles sintéticos o de primera pérdida que agotan agresivamente la línea recién otorgada.*

2. **Regla $F_2$ — Velocidad Transaccional / *Card Testing* (`FLAG_FRAUD_VELOCIDAD`):**
   $$F_{2,i} = \mathbb{I}\Big( \text{TX}_{24h,i} \ge 12 \;\lor\; OV_i \ge 3 \Big)$$
   *Detecta ataques automatizados de prueba de tarjetas (BIN attacks / carding) o saturaciones repetitivas.*

3. **Regla $F_3$ — Salto Atípico de Ticket (`FLAG_FRAUD_TICKET_SPIKE`):**
   $$F_{3,i} = \mathbb{I}\Big( \text{Ratio\_Ticket}_i \ge 3.5\times \;\land\; U_i \ge 70.0\% \Big)$$
   *Identifica consumos anómalos muy por encima de la media histórica del tarjetahabiente combinados con alta presión de saldo.*

4. **Regla $F_4$ — *Account Takeover* / Geo-Anomalía (`FLAG_FRAUD_GEO_ATO`):**
   $$F_{4,i} = \mathbb{I}\Big( \text{Geo\_Anomalía}_i = 1 \;\lor\; \big(M2_i = 0 \land M3_i = 0 \land U_i \ge 85.0\% \land OV_i \ge 2\big) \Big)$$
   *Detecta secuestros de cuenta en tarjetahabientes históricamente sanos o incoherencias geográficas de operación.*

---

### 2.2 Score Compuesto de Riesgo de Fraude y Matriz de Respuesta
Con base en las banderas detonadas y la intensidad continua de las variables transaccionales, se calcula el puntaje acotado $[0, 100]$:

$$S_{\text{fraude}, i} = \text{clip}\Big( 35 F_{1,i} + 25 F_{2,i} + 25 F_{3,i} + 35 F_{4,i} + \min(15, 4 \cdot \max(0, \text{Ratio\_Ticket}_i - 1.5)) + \min(10, 2 \cdot \max(0, \text{TX}_{24h,i} - 6)), \; 0, \; 100 \Big)$$

La respuesta operativa se asigna jerárquicamente:

| Nivel de Alerta Anti-Fraude | Condición Lógica | Acción Operativa Asignada (`ACCION_ANTIFRAUDE`) |
| :--- | :--- | :--- |
| **`CRITICO_BLOQUEO_PREVENTIVO`** | $S_{\text{fraude}, i} \ge 60$ o $\sum F_{k,i} \ge 2$ | `BLOQUEO_INMEDIATO_PLASTICO_Y_LLAMADA_SEGURIDAD` |
| **`ALTO_VERIFICACION_2FA`** | $S_{\text{fraude}, i} \ge 35$ o $\sum F_{k,i} = 1$ | `CHALLENGE_OTP_BIOMETRICO_Y_ALERTA_SMS` |
| **`MODERADO_MONITOREO`** | $15 \le S_{\text{fraude}, i} < 35$ | `MARCAR_SEGUIMIENTO_REGLA_SILENCIOSA` |
| **`BAJO_NORMAL`** | $S_{\text{fraude}, i} < 15$ | `OPERACION_TRANSACCIONAL_NORMAL` |

---

## 3. IMPLEMENTACIONES TÉCNICAS EN CÓDIGO Y PLATAFORMA

1. **Nuevo Módulo `src/engine/fraud_detection.py`:**
   * Define el *dataclass* `FraudParameters`, el catálogo `FRAUD_CATALOG` y la clase `FraudDetectionEngine`.
   * Procesamiento vectorizado en NumPy/Pandas con soporte tanto para telemetría externa como para generación sintética determinística (`random_seed=42`).
   * Método `generate_fraud_summary` para cuantificar la exposición patrimonial protegida en MXN.
2. **Integración en `src/engine/__init__.py`:**
   * Exportación oficial de `FraudParameters`, `FraudDetectionEngine` y `FRAUD_CATALOG`.
3. **Nueva Pestaña 9 en `src/app/dashboard.py` ("🛡️ Escudo Anti-Fraude"):**
   * **Panel de Calibración en Vivo:** *Sliders* interactivos para antigüedad Bust-Out, límite de transacciones en 24h, ratio de salto de ticket y score crítico de bloqueo.
   * **Indicadores Clave (KPIs):** Bloqueos preventivos críticos, alertas Challenge 2FA/OTP, Exposición Patrimonial Protegida (MXN) y Score de fraude promedio.
   * **Gráficas en Plotly:** Incidencia horizontal por patrón sintomático y gráfica de dona de distribución de alertas.
   * **Cola Prioritaria de Casos Sospechosos:** Tabla ordenada de mayor a menor riesgo con las cuentas críticas y de verificación 2FA.
4. **Cobertura de Pruebas Unitarias (`tests/test_rules_engine.py`):**
   * Nuevas pruebas `test_fraud_detection_individual_patterns` y `test_fraud_detection_portfolio_summary`.
   * Suite total: **26 de 26 pruebas aprobadas al 100% en 4.10 segundos**.

---

## 4. RESULTADOS EXPERIMENTALES SOBRE LA CARTERA BASE (2,500 CUENTAS)

Al ejecutar el Escudo Anti-Fraude sobre la cartera de **2,500 contratos** (`random_seed=42`), se obtuvieron las siguientes métricas reales:

### 4.1 Distribución de Alertas y Exposición Patrimonial Protegida
| Nivel de Alerta Anti-Fraude | Número de Cuentas | Participación (%) | Acción Operativa |
| :--- | :---: | :---: | :--- |
| **`CRITICO_BLOQUEO_PREVENTIVO`** | **69** | 2.76% | Bloqueo inmediato y llamada de seguridad |
| **`ALTO_VERIFICACION_2FA`** | **303** | 12.12% | Challenge OTP biométrico y alerta SMS |
| **`MODERADO_MONITOREO`** | **3** | 0.12% | Seguimiento silencioso |
| **`BAJO_NORMAL`** | **2,125** | 85.00% | Operación normal sin fricción al cliente |
| **TOTAL CARTERA EVALUADA** | **2,500** | **100.00%** | **Tasa de Alerta Activa: 14.88% (372 cuentas)** |

* **Exposición Patrimonial Protegida (Líneas resguardadas en alertas Críticas + 2FA):** **\$11,628,000.00 MXN**
* **Score de Fraude Promedio en Cartera:** **7.13 / 100**

---

### 4.2 Incidencia por Patrón Sintomático Detectado
| Regla Sintomática | Casos Detectados | Descripción del Hallazgo |
| :--- | :---: | :--- |
| **Velocidad Transaccional (`VELOCIDAD_TX`)** | 232 | Ráfagas $\ge 12$ operaciones en 24 horas o $\ge 3$ sobregiros. |
| **Account Takeover / Geo-Anomalía (`GEO_ATO`)** | 118 | Incompatibilidad geográfica o irrupción atípica sin mora previa. |
| **Salto Atípico de Ticket (`TICKET_SPIKE`)** | 93 | Consumos $\ge 3.5\times$ el ticket promedio con alta utilización. |
| **Fraude Bust-Out (`BUST_OUT`)** | 5 | Cuentas con antigüedad $\le 6$ meses y saturación $\ge 90\%$. |

---

### 4.3 Caso de Estudio Crítico Real Detectado por el Motor
* **Cliente:** `CLI-10001960`
* **Score de Riesgo de Fraude:** **100.0 / 100** (`CRITICO_BLOQUEO_PREVENTIVO`)
* **Banderas Detonadas:** **3 reglas simultáneas** (`VELOCIDAD_TX`, `TICKET_SPIKE`, `GEO_ATO`)
* **Evidencia Transaccional:** `12` transacciones en 24 horas, salto de ticket de **`5.66x`** sobre su promedio, bandera de **geo-anomalía activa (`1`)** y uso de línea al **`91.73%`**.
* **Acción Automática:** `BLOQUEO_INMEDIATO_PLASTICO_Y_LLAMADA_SEGURIDAD`.

---

## 5. BITÁCORA ACUMULADA DE CONTROL DE CAMBIOS (SEMANAS 1 A 7)

| Versión | Periodo | Módulos e Hitos Agregados | Racional Técnico y de Negocio |
| :---: | :--- | :--- | :--- |
| **v1.0.0** | Línea Base | Contratos Pydantic, pipeline comportamental y árbol de prelación jerárquica. | Sustituir hojas de cálculo manuales por un motor determinístico auditable. |
| **v1.5.0** | Semana 1 | Simulador *Champion / Challenger*, Matriz bidimensional FICO y Gauge UI. | Evitar despliegues a ciegas y dimensionar límites por deciles. |
| **v2.0.0** | Semana 2 | Sistema de Alertas Tempranas (EWS) y semáforos IFRS 9 Stage 2. | Interceptar deterioro financiero con 30-60 días de anticipación. |
| **v2.5.0** | Semana 3 | Reporting oficial en PDF (ReportLab + SHA-256) y Excel `.xlsx` multi-hoja. | Emitir expedientes auditables con valor probatorio para comités. |
| **v3.0.0** | Semana 4 | Pruebas de Estrés Masivo (100k en 1.68 s) y choques macroeconómicos. | Demostrar escalabilidad lineal $\mathcal{O}(N)$ y absorción de crisis. |
| **v3.5.0** | Semana 5 | Explicabilidad Algorítmica (XAI), *Waterfall* y Derecho a la Explicación CNBV. | Erradicar modelos "caja negra" y entregar planes de rehabilitación. |
| **v4.0.0** | Semana 6 | Módulo Actuarial IFRS 9 ($PD, LGD, EAD, EL$) y Rentabilidad RAROC (Tab 8). | Cuantificar ahorro en reservas (\$550.8k MXN) y retorno sobre capital. |
| **v4.5.0** | **Semana 7 (Actual)** | **Escudo Anti-Fraude Transaccional (`fraud_detection.py`) y Tab 9 en vivo.** | **Proteger \$11.62M MXN contra clonación, Bust-Out, Card Testing y ATO.** |

---

## 6. PLAN DE TRABAJO FINAL (SEMANA 8 — CIERRE DEFINITIVO DEL 3ER PARCIAL)

1. **Semana 8: Empaquetado Docker Enterprise y Consolidación Final:**
   * Creación de `Dockerfile` optimizado y `docker-compose.yml` para despliegue portable en servidores bancarios privados (*On-Premises / Private Cloud*).
   * Consolidación de la Memoria Técnica Definitiva de Residencia Profesional para la División de Informática del TESE.

---

## 7. FIRMAS DE CONFORMIDAD Y AVAL INSTITUCIONAL

Se entrega el presente informe metodológico en cumplimiento con los lineamientos académicos de la Residencia Profesional de la División de Informática del Tecnológico de Estudios Superiores de Ecatepec.

<br><br>

```
_____________________________________________          _____________________________________________
        Marco Antonio Oroza Ortega                                Asesor Académico / Revisor
                 Residente                                         División de Informática
    Tecnológico de Estudios Superiores de Ecatepec          Tecnológico de Estudios Superiores de Ecatepec
```

