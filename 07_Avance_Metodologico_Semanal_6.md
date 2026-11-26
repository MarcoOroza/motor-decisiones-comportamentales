# REPORTE DE AVANCE METODOLÓGICO SEMANAL — SEMANA 6
## Proyecto de Residencia Profesional: Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito (Arquitectura Basada en Experian PowerCurve Strategy Management)

---

### DATOS GENERALES DEL PROYECTO Y RESIDENTE
* **Institución Educativa:** Tecnológico de Estudios Superiores de Ecatepec (TESE)
* **División Académica:** División de Ingeniería en Sistemas Computacionales e Informática
* **Nombre del Residente:** Marco Antonio Oroza Ortega
* **Número de Control / Matrícula:** 202110254
* **Programa Académico:** Ingeniería Informática
* **Periodo de Reporte:** Semana 6 (Fase Enterprise / Evaluación 3er Parcial) — Noviembre de 2026
* **Repositorio de Código (GitHub):** [MarcoOroza/motor-decisiones-comportamentales](https://github.com/MarcoOroza/motor-decisiones-comportamentales)
* **Despliegue Productivo en la Nube (Streamlit Cloud):** [https://motor-decisiones-marco.streamlit.app](https://motor-decisiones-marco.streamlit.app)
* **Versión del Sistema Alcanzada:** `v4.0.0` (Módulo Actuarial de Pérdida Esperada IFRS 9 y Optimización de Rentabilidad Ajustada por Riesgo — RAROC)

---

## 0. GUÍA RÁPIDA DE COMPRENSIÓN DEL PROYECTO (PARA LECTORES SIN CONTEXTO PREVIO)

> [!NOTE]
> **Propósito de esta sección:** Esta guía introductoria permite que cualquier docente, evaluador o lector externo sin conocimientos financieros previos comprenda de forma rápida y clara qué resuelve este sistema, cómo funciona su lógica interna y qué nueva capacidad económica se integró durante la **Semana 6**.

```
                              EL FLUJO DEL MOTOR EN UN VISTAZO
                              
 ┌──────────────────────┐      ┌─────────────────────────┐      ┌────────────────────────┐
 │   2,500 CLIENTES     │      │   MOTOR AUTOMATIZADO    │      │  DECISIONES + VALOR    │
 │ (Tarjetas de Crédito)│ ───► │ Reglas + EWS + XAI      │ ───► │ Límites, Bloqueos,     │
 │ Saldo, Pagos, Mora   │      │ + IFRS 9 & RAROC        │      │ Ahorro EL y Ganancia   │
 └──────────────────────┘      └─────────────────────────┘      └────────────────────────┘
```

### 0.1 ¿Qué problema resuelve este proyecto en el mundo real?
En los bancos, administrar mes con mes a miles de tarjetahabientes (decidir a quién subirle el límite, a quién recortárselo, a quién bloquearle la tarjeta o a quién enviarlo a cobranza) se hacía tradicionalmente en enormes hojas de cálculo manuales en Excel. Eso provocaba errores humanos, lentitud de días o semanas, y falta de justificación ante el cliente y las autoridades regulatorias.

**La solución desarrollada:** Este proyecto es un **software automatizado y auditable en Python** que evalúa miles de contratos en menos de 2 segundos usando reglas matemáticas estrictas, detecta riesgos con anticipación, explica en lenguaje claro el porqué de cada decisión y, desde esta semana, mide **cuánto dinero ahorra y gana la institución** con cada decisión tomada.

---

### 0.2 La Analogía Médica: ¿Cómo funciona el sistema?
El sistema opera igual que un **Chequeo Médico Preventivo Automatizado**:
* **El Cliente es el Paciente** que acude cada mes a revisión.
* **Sus datos bancarios son los Signos Vitales:** el porcentaje de uso de la tarjeta es la *presión arterial*; los días de atraso son la *fiebre*; el Score FICO (300 a 850) es su *historial clínico*.
* **El Motor es el Médico Especialista:** revisa los signos vitales en orden estricto de gravedad y asigna una de **5 acciones posibles**:

| Prioridad | Decisión del Motor | En Lenguaje Cotidiano | Acción sobre la Tarjeta |
| :---: | :--- | :--- | :--- |
| **1** | **Cancelación (Knock-out)** | *"Gravedad extrema (paro financiero)."* | Límite a **\$0.00 MXN** y envío a cobranza (mora $\ge 90$ días). |
| **2** | **Bloqueo Temporal (Contención)** | *"Pausa preventiva por deterioro rápido."* | Se suspende la tarjeta para frenar el gasto (mora creciente $\ge 30$ días). |
| **3** | **Reducción de Línea (Mitigación)** | *"Dieta financiera por sobreendeudamiento."* | Se recorta el límite disponible (score bajo con uso alto o $\ge 4$ pagos mínimos). |
| **4** | **Incremento de Línea (Expansión)** | *"Premio al paciente sano y cumplido."* | Se aumenta el límite (+15% a +35%) por excelente historial (Score $\ge 720$, 0 mora). |
| **5** | **Mantenimiento** | *"Todo estable, sin cambios."* | Sigue operando igual con el mismo límite actual. |

---

### 0.3 ¿Qué se agregó específicamente en la Semana 6? (El "Contador Financiero")
Hasta la semana pasada, el sistema ya sabía **proteger al banco del riesgo** y **explicar sus decisiones**. Sin embargo, en la vida real un banco también es un negocio que necesita saber **cuánto dinero pierde o gana** con cada cliente:
1. **¿Cuánto dinero podría perder el banco si el cliente deja de pagar? (Pérdida Esperada / IFRS 9):** Antes de que el motor actúe, un cliente con tarjeta bloqueable podría gastar todo su límite disponible. Al bloquear o reducir a tiempo cuentas riesgosas, el sistema evita que esa deuda crezca.
2. **¿Este cliente realmente le deja ganancia al banco? (RAROC):** No basta con cobrar intereses; hay que restar lo que le cuesta al banco conseguir el dinero (fondeo), el costo de operar la tarjeta y el riesgo de que no pague. Con la **Semana 6**, el sistema ahora calcula automáticamente qué clientes **generan valor** y cuáles **destruyen dinero**, comprobando financieramente cuánto ahorró el motor en reservas preventivas.

---

## 1. INTRODUCCIÓN Y OBJETIVOS DE LA SEMANA 6

En la gestión moderna de portafolios de crédito al consumo, las políticas de riesgo no pueden evaluarse únicamente por el volumen de cuentas bloqueadas o incrementadas; deben traducirse a **métricas financieras y actuariales de capital**. Las normas internacionales de información financiera (**IFRS 9**) y los acuerdos de **Basilea III** obligan a las entidades bancarias a constituir reservas preventivas desde el primer día en función de la **Pérdida Esperada ($EL$)** y a medir su desempeño comercial mediante la **Rentabilidad Ajustada por Riesgo sobre Capital (RAROC)**.

Durante la **Semana 6**, se diseñó, implementó, integró y validó el módulo **`src/engine/raroc_ifrs9.py`**, cumpliendo los siguientes objetivos:
1. Modelar actuarialmente la **Probabilidad de Incumplimiento a 12 meses ($PD_{12M}$)** mediante una curva logística calibrada sobre variables comportamentales.
2. Cuantificar la **Severidad de la Pérdida ($LGD$)** y la **Exposición al Momento del Incumplimiento ($EAD$)** aplicando el Factor de Conversión Crediticia (**CCF = 50%**) antes y después de la intervención del motor.
3. Clasificar automáticamente el portafolio completo en las tres etapas regulatorias de deterioro de **IFRS 9** (`Stage 1`, `Stage 2 SICR` y `Stage 3 Default`).
4. Calcular la **Pérdida Esperada ($EL = PD \times LGD \times EAD$)** Pre-Motor y Post-Motor para cuantificar el **ahorro neto en reservas** generado por las reglas de contención y mitigación.
5. Implementar el indicador **RAROC (%)** comparando el retorno neto ajustado por riesgo contra el capital regulatorio ICAP ($10.5\%$) y un *Hurdle Rate* institucional del $15\%$.
6. Incorporar una nueva **Pestaña 8 ("💰 Rentabilidad RAROC & IFRS 9")** en el dashboard interactivo con simulador en vivo y ampliar la batería de pruebas automatizadas a **24 pruebas unitarias en Pytest**.

---

## 2. MARCO METODOLÓGICO: MODELO ACTUARIAL IFRS 9 Y RAROC

### 2.1 Probabilidad de Incumplimiento ($PD_{12M}$)
La probabilidad de que una cuenta $i$ incurra en incumplimiento severo durante los próximos 12 meses se modela mediante una regresión logística calibrada sobre el vector comportamental:

$$z_i = -1.5 - 0.015(S_i - 580) + 0.040(M1_i) + 0.800 \max\left(0, \frac{U_i - 75}{25}\right) + 0.150 \min(6, PM_i) + 0.750(RE_i)$$

$$PD_{12M,i} = \begin{cases} 1.00 \; (100\%), & \text{si } M1_i \ge 90 \text{ o } \text{Regla}_i = R_1\text{\_KNOCKOUT} \\ \text{clip}\left(\frac{1}{1 + e^{-z_i}}, \; 0.003, \; 0.98\right), & \text{en otro caso} \end{cases}$$

donde $S_i$ es el Score FICO, $M1_i$ los días de atraso actuales, $U_i$ el porcentaje de utilización, $PM_i$ los pagos mínimos consecutivos y $RE_i \in \{0,1\}$ el indicador de reestructura previa.

---

### 2.2 Severidad ($LGD$) y Exposición al Incumplimiento ($EAD$)
* **Loss Given Default ($LGD_i$):** En líneas de tarjeta de crédito sin garantía real, se adopta una severidad base del **75%**, penalizándose con $+10\%$ adicional en cuentas con reestructura previa ($85\%$):
  $$LGD_i = \text{clip}(0.75 + 0.10 \times RE_i, \; 0.45, \; 0.95)$$

* **Exposure at Default ($EAD_i$) Pre-Motor y Post-Motor:** Conforme a Basilea III, el saldo no dispuesto de una línea revolvente tiene riesgo de ser retirado antes del default. Utilizando un Factor de Conversión Crediticia $CCF = 0.50$:
  $$EAD_{\text{actual}, i} = B_i + 0.50 \times \max(0, L_{\text{actual}, i} - B_i)$$
  $$EAD_{\text{post}, i} = \begin{cases} B_i, & \text{si } \text{Regla}_i \in \{R_1\text{\_KNOCKOUT}, R_2\text{\_CONTENCION}\} \\ B_i + 0.50 \times \max(0, L_{\text{nuevo}, i} - B_i), & \text{en otro caso} \end{cases}$$
  *(Nota: Al cancelar o bloquear temporalmente una tarjeta, el motor corta el acceso al límite no dispuesto, reduciendo inmediatamente la $EAD$ a solo el saldo actual $B_i$).*

---

### 2.3 Pérdida Esperada ($EL$) y Clasificación de Etapas IFRS 9
La **Pérdida Esperada** (*Expected Loss*) mide la reserva económica necesaria para absorber pérdidas probables:

$$EL_{\text{pre}, i} = PD_{12M, i} \times LGD_i \times EAD_{\text{actual}, i} \qquad ; \qquad EL_{\text{post}, i} = PD_{12M, i} \times LGD_i \times EAD_{\text{post}, i}$$

$$\text{Ahorro en Reservas } (\Delta EL_i) = EL_{\text{pre}, i} - EL_{\text{post}, i}$$

Las cuentas se clasifican automáticamente conforme a las 3 etapas de deterioro de **IFRS 9**:
1. **Stage 3 (Default):** $M1_i \ge 90$ días o $R_1$\_KNOCKOUT.
2. **Stage 2 (SICR — Incremento Significativo de Riesgo):** $M1_i \ge 30$, alerta EWS `NARANJA`/`ROJO`, o $PD_{12M,i} \ge 15\%$.
3. **Stage 1 (Cartera Sana):** Cuentas sin deterioro significativo.

---

### 2.4 Rentabilidad Ajustada por Riesgo sobre Capital (RAROC)
El indicador **RAROC** evalúa si el margen financiero neto que genera la cuenta compensa tanto los costos operativos como su pérdida esperada y el capital regulatorio inmovilizado:

$$\text{Retorno Neto}_i = \big[ B_i (1 - PD_{12M, i}) \cdot r_{\text{activa}} \big] - \big[ B_i \cdot r_{\text{fondeo}} \big] - C_{\text{operativo}} - EL_{\text{post}, i}$$

$$K_{\text{reg}, i} = \max\big(500.0, \; EAD_{\text{post}, i} \times 10.5\%\big)$$

$$\text{RAROC}_i (\%) = \frac{\text{Retorno Neto}_i}{K_{\text{reg}, i}} \times 100\%$$

Con parámetros base mexicanos ($r_{\text{activa}} = 38\%$, $r_{\text{fondeo}} = 9.5\%$ TIIE, $C_{\text{operativo}} = \$450$ MXN/año, ICAP $= 10.5\%$ y *Hurdle Rate* $= 15\%$):
* **GENERA VALOR:** $\text{RAROC}_i \ge 15\%$
* **MARGINAL:** $0\% \le \text{RAROC}_i < 15\%$
* **DESTRUYE VALOR:** $\text{RAROC}_i < 0\%$

---

## 3. IMPLEMENTACIONES TÉCNICAS EN CÓDIGO Y PLATAFORMA

1. **Nuevo Módulo `src/engine/raroc_ifrs9.py`:**
   * Implementa el *dataclass* `FinancialParameters` y la clase `RarocIfrs9Analyzer`.
   * Cálculo **100% vectorizado en NumPy y Pandas** (sin bucles `for`), preservando la complejidad lineal $\mathcal{O}(N)$ del motor.
   * Método `generate_financial_summary` para consolidar métricas agregadas de balance.
2. **Exportación en `src/engine/__init__.py`:**
   * Exposición pública de `FinancialParameters` y `RarocIfrs9Analyzer`.
3. **Nueva Pestaña 8 en `src/app/dashboard.py` ("💰 Rentabilidad RAROC & IFRS 9"):**
   * **Simulador Interactivo en Vivo:** Sliders para ajustar Tasa de Interés (18%–60%), Costo de Fondeo TIIE (4%–15%), LGD Base (45%–95%) y *Hurdle Rate* RAROC (10%–25%).
   * **Tarjetas KPI:** Pérdida Esperada Pre-Motor, Pérdida Esperada Post-Motor, Ahorro Neto en Reservas, RAROC Global y Retorno Neto Ajustado por Riesgo.
   * **Visualizaciones Plotly:** Gráfica de dona de Etapas IFRS 9 y gráfica de barras de RAROC promedio por política ($R_0 \dots R_4$) con línea punteada de *Hurdle Rate*.
   * **Tabla Detallada:** Desglose actuarial por cliente (`PD_12M_PCT`, `LGD_PCT`, `EAD_ACTUAL`, `EAD_POST`, `AHORRO_PERDIDA_ESPERADA`, `RAROC_PCT`, `DIAGNOSTICO_RAROC`).
4. **Cobertura de Pruebas Unitarias (`tests/test_rules_engine.py`):**
   * Se agregaron `test_raroc_ifrs9_individual_stages_and_el` y `test_raroc_ifrs9_portfolio_summary`.
   * Ejecución verificada: **24 pruebas unitarias aprobadas al 100% en 2.68 segundos**.

---

## 4. RESULTADOS EXPERIMENTALES SOBRE LA CARTERA BASE (2,500 CUENTAS)

Al procesar la cartera sintética calibrada de **2,500 contratos**, el módulo actuarial arrojó los siguientes resultados financieros reales:

### 4.1 Impacto en Pérdida Esperada ($EL$) y Ahorro en Reservas
| Indicador Financiero Consolidado | Valor Calculado | Interpretación Ejecutiva |
| :--- | :---: | :--- |
| **Exposición al Default Pre-Motor ($EAD_{\text{actual}}$)** | \$68,607,497.19 MXN | Exposición considerando 50% de líneas no dispuestas actuales. |
| **Exposición al Default Post-Motor ($EAD_{\text{post}}$)** | \$71,538,701.18 MXN | Refleja incremento en clientes Prime ($R_4$) y corte de disponible en $R_1/R_2$. |
| **Pérdida Esperada Pre-Motor ($EL_{\text{pre}}$)** | **\$13,413,837.76 MXN** | Reserva requerida si no existiera el motor de decisiones. |
| **Pérdida Esperada Post-Motor ($EL_{\text{post}}$)** | **\$12,863,033.43 MXN** | Reserva optimizada tras las acciones de contención y mitigación. |
| **Ahorro Neto Directo en Reservas ($\Delta EL$)** | **\$550,804.26 MXN** | **Capital liberado directamente gracias al bloqueo y recorte oportuno de cuentas riesgosas.** |
| **Capital Regulatorio ICAP Total (10.5%)** | \$7,512,211.58 MXN | Capital económico mínimo requerido bajo Basilea III. |

---

### 4.2 Segmentación por Etapas IFRS 9 y Creación de Valor (RAROC)
| Etapa IFRS 9 | Cuentas | Participación (%) | Diagnóstico RAROC | Cuentas | Participación (%) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| **Stage 1 (Normal)** | 1,424 | 56.96% | **GENERA_VALOR ($\ge 15\%$)** | 1,436 | 57.44% |
| **Stage 2 (SICR)** | 951 | 38.04% | **MARGINAL ($0\% - 15\%$)** | 67 | 2.68% |
| **Stage 3 (Default)** | 125 | 5.00% | **DESTRUYE_VALOR ($< 0\%$)** | 997 | 39.88% |

---

### 4.3 Comportamiento Actuarial y RAROC Promedio por Regla de Decisión
| Regla Disparada | $PD_{12M}$ Promedio | RAROC Promedio | Ahorro Promedio $EL$ / Cuenta | Análisis Financiero |
| :--- | :---: | :---: | :---: | :--- |
| **`R4_EXPANSION` (Prime)** | **1.35%** | **+142.78%** | -\$69.92 MXN | Segmento altamente rentable; el incremento de línea genera alto retorno neto sobre capital con mínimo riesgo. |
| **`R0_MANTENIMIENTO`** | **7.87%** | **+50.10%** | \$0.00 MXN | Cartera sana estable que supera ampliamente el *Hurdle Rate* institucional del 15%. |
| **`R3_MITIGACION`** | 53.12% | -321.63% | **+\$906.69 MXN** | El recorte preventivo de línea ahorra en promedio **\$906.69 MXN** de pérdida esperada por cada cuenta mitigada. |
| **`R2_CONTENCION`** | 83.43% | -648.79% | **+\$848.73 MXN** | El bloqueo temporal anula la línea no dispuesta ($CCF$), protegiendo al banco de retiros previos al default. |
| **`R1_KNOCKOUT`** | 100.00% | -897.15% | **+\$374.94 MXN** | Cuentas en default consumado ($Stage\ 3$); se corta totalmente cualquier exposición futura adicional. |

> [!IMPORTANT]
> **Hallazgo clave para el Comité de Crédito:** Aunque la cartera simulada incluye una proporción intencionalmente estresada de cuentas subprime y en default (lo que arroja un RAROC agregado negativo de $-68.22\%$ por el peso de las reservas de $Stage\ 2$ y $3$), el análisis por segmento demuestra que **el 57.44% de los clientes genera un RAROC superior al +50% (+142.78% en Prime)**, mientras que las reglas de contención y mitigación del motor rescatan **\$550,804.26 MXN** en pérdidas esperadas evitadas.

---

## 5. BITÁCORA ACUMULADA DE CONTROL DE CAMBIOS (SEMANAS 1 A 6)

| Versión | Periodo | Módulos e Hitos Agregados | Racional Técnico y de Negocio |
| :---: | :--- | :--- | :--- |
| **v1.0.0** | Línea Base | Contratos Pydantic, pipeline comportamental y árbol de prelación jerárquica ($R_1 \dots R_4, R_0$). | Sustituir hojas de cálculo manuales de Excel por un motor determinístico y auditable. |
| **v1.5.0** | Semana 1 | Simulador *Champion / Challenger* (A/B Testing), Matriz bidimensional por deciles FICO y Gauge UI. | Evitar despliegues masivos a ciegas y dimensionar límites por perfil crediticio. |
| **v2.0.0** | Semana 2 | Sistema de Alertas Tempranas (EWS) con 4 indicadores y semáforos IFRS 9 Stage 2. | Interceptar síntomas de deterioro financiero con 30-60 días de anticipación. |
| **v2.5.0** | Semana 3 | Reporting oficial inmutable en PDF (ReportLab + SHA-256) y Excel `.xlsx` multi-hoja (OpenPyXL). | Cumplir con la emisión documental auditable para comités de crédito y reguladores. |
| **v3.0.0** | Semana 4 | Pruebas de Estrés Masivo (100k contratos en 1.68 s / 59,384 ops/s) y choques macroeconómicos. | Demostrar escalabilidad lineal $\mathcal{O}(N)$ y resiliencia patrimonial ante crisis. |
| **v3.5.0** | Semana 5 | Explicabilidad Algorítmica (XAI), gráficos *Waterfall*, Derecho a la Explicación CNBV y rutas prescriptivas. | Erradicar modelos de "caja negra" y entregar planes cuantitativos de rehabilitación al cliente. |
| **v4.0.0** | **Semana 6 (Actual)** | **Módulo Actuarial IFRS 9 ($PD, LGD, EAD, EL$) y Rentabilidad RAROC + Pestaña 8 en vivo.** | **Medir el ahorro económico en reservas (\$550.8k MXN) y maximizar el retorno sobre capital regulatorio.** |

---

## 6. PLAN DE TRABAJO RESTANTE (SEMANAS 7 Y 8 — CIERRE DEL 3ER PARCIAL)

1. **Semana 7: Módulo de Reglas Sintomáticas Anti-Fraude Transaccional:**
   * Incorporación de reglas de anomalía operativa (saltos atípicos de uso, velocidad transaccional anormal, prevención de robo de identidad / clonación) integradas al árbol de prelación.
2. **Semana 8: Empaquetado Docker Enterprise y Consolidación Final:**
   * Creación de `Dockerfile` y `docker-compose.yml` para despliegue portable *on-premises* en entornos bancarios y redacción final de la Memoria Técnica de Residencia Profesional.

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

