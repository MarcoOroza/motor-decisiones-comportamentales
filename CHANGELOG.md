# Bitácora de Versiones del Proyecto (Changelog)
## Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito
### (Arquitectura Basada en Experian PowerCurve Strategy Management)

**Institución Académica:** Tecnológico de Estudios Superiores de Ecatepec (TESE)  
**División Académica:** División de Informática  
**Autor / Residente:** Marco Antonio Oroza Ortega  
**Proyecto de Residencia Profesional**  

---

Todas las modificaciones notables y evoluciones metodológicas de este proyecto se documentan en este archivo conforme al estándar *Keep a Changelog*, adaptado para el seguimiento académico y de ingeniería de software.

## [5.0.0] - Semana 8 (Noviembre 2026) — Empaquetado Docker Enterprise y Cierre Definitivo de Residencia (100%)
### 🚀 Agregado (New Features)
- **Contenerización Enterprise (`Dockerfile`, `docker-compose.yml`, `.dockerignore`):**
  - Imagen optimizada basada en `python:3.11-slim` con caché de dependencias, usuario sin privilegios (`appuser`), puerto `8501` y `HEALTHCHECK` nativo sobre el endpoint de Streamlit.
  - Orquestación declarativa con Docker Compose (`powercurve-engine`) y perfil dedicado `test` (`test-suite`) para correr `pytest -v` en CI/CD.
- **2 Pruebas Finales de Integración y Despliegue en `tests/test_rules_engine.py`:**
  - `test_end_to_end_enterprise_pipeline_all_modules`: Valida la ejecución secuencial de extremo a extremo de todos los módulos (Pydantic, Feature Engineering, Prelación, EWS, XAI, IFRS 9/RAROC, Escudo Anti-Fraude, PDF y Excel).
  - `test_deployment_artifacts_exist`: Verifica la existencia y directivas de seguridad de los artefactos Docker.
  - Batería final consolidada: **28 pruebas automatizadas (100% exitosas)**.
- **Consolidación Final de Residencia Profesional:** Cierre del 100% del programa Enterprise ante la División de Informática del TESE.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Portabilidad Bancaria *On-Premises* y *Private Cloud*:** Las instituciones financieras prohíben depender de configuraciones manuales en servidores. Empaquetar todo el motor en contenedores Docker reproducibles garantiza despliegues idénticos, seguros (principio de mínimo privilegio) y listos para auditoría de infraestructura.

---

## [4.5.0] - Semana 7 (Noviembre 2026) — Escudo Anti-Fraude Transaccional y Detección de Anomalías
### 🚀 Agregado (New Features)
- **Módulo `src/engine/fraud_detection.py`:** Motor vectorizado de reglas sintomáticas anti-fraude (`FraudDetectionEngine`) para detección temprana de ataques transaccionales.
- **4 Patrones Sintomáticos de Fraude (`FRAUD_CATALOG`):**
  1. `FLAG_FRAUD_BUST_OUT`: Cuentas jóvenes ($\le 6$ meses) con saturación agresiva ($\ge 90\%$) o sobregiros tempranos.
  2. `FLAG_FRAUD_VELOCIDAD`: Ráfagas de *Card Testing* ($\ge 12$ transacciones en 24h) o $\ge 3$ sobregiros.
  3. `FLAG_FRAUD_TICKET_SPIKE`: Saltos atípicos de ticket ($\ge 3.5\times$ el promedio histórico) con utilización elevada ($\ge 70\%$).
  4. `FLAG_FRAUD_GEO_ATO`: Sospecha de *Account Takeover (ATO)* o anomalías geográficas en cuentas sin morosidad previa.
- **Score Compuesto de Riesgo de Fraude [0-100] y Acciones Operativas:**
  - Clasificación en `CRITICO_BLOQUEO_PREVENTIVO` (bloqueo inmediato de plástico), `ALTO_VERIFICACION_2FA` (challenge OTP/biométrico), `MODERADO_MONITOREO` y `BAJO_NORMAL`.
- **Pestaña 9 Interactiva en el Dashboard (`src/app/dashboard.py`):**
  - "🛡️ Escudo Anti-Fraude": Calibración en vivo de umbrales, KPIs de exposición patrimonial protegida (**\$11,628,000.00 MXN** en cartera base), distribución de patrones y cola prioritaria de casos sospechosos.
- **2 Nuevas Pruebas Unitarias en Pytest:** `test_fraud_detection_individual_patterns` y `test_fraud_detection_portfolio_summary`, elevando la suite total a **26 pruebas unitarias (100% exitosas)**.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Defensa Operativa en Tiempo Real:** Un motor crediticio tradicional evalúa cortes mensuales, pero un ataque de clonación o *Account Takeover* puede vaciar una línea de crédito en cuestión de horas. Estas reglas sintomáticas protegen el patrimonio de la institución y del tarjetahabiente antes de que se consume el quebranto.

---

## [4.0.0] - Semana 6 (Noviembre 2026) — Optimización Financiera RAROC y Pérdida Esperada (IFRS 9 PD/LGD/EAD)
### 🚀 Agregado (New Features)
- **Módulo `src/engine/raroc_ifrs9.py`:** Motor actuarial y financiero vectorizado para el cálculo de **Pérdida Esperada (Expected Loss - EL)** bajo la norma internacional **IFRS 9** y **Rentabilidad Ajustada por Riesgo sobre Capital (RAROC)**.
- **Modelado Actuarial de Parámetros de Riesgo (`RarocIfrs9Analyzer`):**
  - **Probabilidad de Incumplimiento a 12 meses ($PD_{12M}$):** Función logística calibrada por Score FICO, días de atraso, saturación de línea, fatiga de pagos mínimos y antecedente de reestructura ($PD=100\%$ en Default $M1 \ge 90$).
  - **Severidad de la Pérdida ($LGD$):** Calibrada al $75\%$ base en consumo sin garantía (escalando a $85\%$ en cuentas reestructuradas).
  - **Exposición al Momento del Incumplimiento ($EAD$):** Cálculo Pre-Decisión y Post-Decisión incorporando el Factor de Conversión Crediticia ($CCF = 50\%$) sobre la línea disponible no dispuesta, anulando el disponible en cuentas canceladas ($R_1$) o bloqueadas ($R_2$).
  - **Clasificación Automática en Etapas IFRS 9:** Segmentación en `Stage 1 (Normal)`, `Stage 2 (SICR - Deterioro Significativo)` y `Stage 3 (Default)`.
- **Evaluación Económica RAROC:**
  - Cálculo de ingreso financiero neto de probabilidad de incumplimiento, costo de fondeo (TIIE $9.5\%$), costo operativo ($\$450$ MXN/año), pérdida esperada y capital regulatorio ICAP ($10.5\%$).
  - Clasificación automática por creación de valor respecto al *Hurdle Rate* institucional ($15\%$): `GENERA_VALOR (>=15%)`, `MARGINAL (0%-15%)` y `DESTRUYE_VALOR (<0%)`.
- **Pestaña 8 Interactiva en el Dashboard (`src/app/dashboard.py`):**
  - "💰 Rentabilidad RAROC & IFRS 9": Simulador en vivo de parámetros financieros (tasa de interés, TIIE, LGD, Hurdle Rate), KPIs de ahorro en pérdida esperada (**\$550,804.26 MXN** en cartera base), gráfica de Etapas IFRS 9 y gráfica de RAROC promedio por política.
- **2 Nuevas Pruebas Unitarias en Pytest:** `test_raroc_ifrs9_individual_stages_and_el` y `test_raroc_ifrs9_portfolio_summary`, elevando la batería total a **24 pruebas unitarias (100% exitosas)**.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Puente entre Riesgo y Rentabilidad Bancaria:** Un comité de crédito no solo busca minimizar pérdidas, sino maximizar el retorno ajustado por el capital regulatorio exigido por Basilea III. Este módulo demuestra cuantitativamente cuánto dinero ahorra el motor en reservas IFRS 9 al contener cuentas deterioradas y qué tan rentables ($+142.78\%$ RAROC promedio) son las expansiones en el segmento Prime.

---

## [3.5.0] - Semana 5 (Noviembre 2026) — Módulo de Explicabilidad Algorítmica (XAI), Atribución Local y Derecho a la Explicación
### 🚀 Agregado (New Features)
- **Módulo `src/engine/explainability.py`:** Motor determinístico de explicabilidad algorítmica (Explainable AI - XAI) y atribución local de factores causales de riesgo.
- **Descomposición Vectorial de Drivers de Riesgo (`RiskExplainer`):**
  - Desglose ponderado de 5 dimensiones críticas de estrés/mérito:
    1. *Morosidad y Roll-Forward:* Impacto de atraso reciente ($M_1$) y aceleración temporal ($M_1 - M_2$).
    2. *Saturación de Línea:* Presión por sobreutilización crediticia ($\ge 75\%$ fatiga, $\ge 95\%$ crítico).
    3. *Déficit de Score Comportamental:* Distancia respecto a la cota Prime ($720$) o Subprime ($580$).
    4. *Fatiga de Pagos Mínimos:* Estrés por efecto "cinta de correr" o revolvencia crónica ($\ge 4$ periodos).
    5. *Riesgo Estructural:* Penalización por sobregiros en últimos 6 meses y marcas de reestructuración previa.
  - Normalización local de pesos relativos ($\sum \text{shares} = 100\%$) para identificar el `FACTOR_PRINCIPAL_RIESGO`, `FACTOR_SECUNDARIO_RIESGO` y `PCT_CONTRIBUCION_PRINCIPAL`.
- **Visualización Interactiva en Cascada (Waterfall Chart en Plotly):**
  - Integración en Pestaña 4 ("🔍 Expediente y Auditoría 360°") de un gráfico de cascada que muestra cómo cada variable resta o suma solvencia a partir de la capacidad teórica base, culminando en la calificación neta.
- **Cumplimiento Regulatorio del "Derecho a la Explicación":**
  - Generación de dictámenes transparentes en lenguaje natural amigable y sin tecnicismos opacos para el acreditado, fundamentado en el Artículo 65 de la Circular Única de Bancos (CNBV), Basilea III Pilar 2 y la LTOSF.
- **Ruta de Rehabilitación Crediticia Prescriptiva:**
  - Emisión de recomendaciones cuantitativas exactas para el cliente (e.g., monto específico en MXN a abonar para regresar al 75% de uso, o número de ciclos continuos de pago para no generar intereses requeridos para recuperar la elegibilidad de crédito).
- **Enriquecimiento Masivo de Cartera (Batch XAI Analytics):**
  - Ampliación de la tabla de auditoría en Pestaña 5 con las columnas de factor principal y porcentaje de contribución.
  - Gráfico horizontal de distribución de causas raíz predominantes en la cartera filtrada.
- **3 Nuevas Pruebas Unitarias Automatizadas en Pytest:**
  - `test_explainability_individual_adverse_account`: Verifica convergencia al 100% de pesos y coherencia causal en cuentas con mitigación.
  - `test_explainability_individual_prime_account`: Valida la atribución de mérito crediticio positivo en expansiones Prime.
  - `test_explainability_portfolio_batch`: Comprueba el enriquecimiento vectorial no-nulo sobre la cartera íntegra.
  - La suite se eleva a **22 pruebas unitarias automatizadas (100% exitosas)**.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Erradicación de Algoritmos "Caja Negra" (Black-Box AI):** Los órganos reguladores del sistema financiero (CNBV, Banxico y CONDUSEF) sancionan los modelos que niegan crédito o reducen líneas sin fundamentación explícita. Este módulo dota al motor de transparencia algorítmica total (*White-Box System*).
- **Empoderamiento y Retención del Acreditado:** En lugar de una notificación punitiva unilateral, el acreditado recibe una prescripción matemática transparente con los pasos exactos para rehabilitar su línea de crédito, reduciendo quejas operativas y fomentando la salud financiera de la cartera.

---

## [3.0.0] - Semana 4 (Noviembre 2026) — Pruebas de Estrés Masivo (100k) y Cierre de Residencia (100%)
### 🚀 Agregado (New Features)
- **Módulo `src/engine/stress_testing.py`:** Suite especializada de pruebas de carga computacional masiva y análisis de sensibilidad macroeconómica.
- **Benchmark de Escalabilidad Computacional Masiva (`run_scalability_benchmark`):**
  - Evaluación empírica en memoria RAM de lotes crecientes: 2,500, 10,000, 25,000, 50,000 y 100,000 contratos sintéticos.
  - Medición certificada de throughput máximo: **59,384 contratos / segundo**.
  - Medición de latencia asintótica: **16.84 microsegundos por contrato** (0.017 ms, cumpliendo ampliamente el SLA bancario < 1 ms).
  - Tiempo total de inferencia a 100,000 cuentas: **1.68 segundos** con un consumo pico de apenas **76.62 MB de RAM**.
  - Demostración de complejidad computacional asintótica $\mathcal{O}(N)$ lineal gracias a la vectorización completa en NumPy y Pandas sin ciclos iterativos en el núcleo decisorio.
- **Simulador de Choques Macroeconómicos de Sensibilidad (`apply_macroeconomic_shock` & `run_stress_scenario_comparison`):**
  - Modelado de 3 regímenes sistémicos según directrices de Banco de México, CNBV e IFRS 9:
    1. *Línea Base (Condiciones Normales):* Régimen estándar con expansión neta de +$3.4M MXN y 25.0% de aumentos.
    2. *Recesión Económica:* Choque de inflación y mora +15%, uso +15% y caída de score -35 pts. Contracción defensiva neta de -$2.06M MXN y aumento de bloqueos al 22.2%.
    3. *Crisis Sistémica Severa:* Desempleo generalizado, corrida de líneas +25%, mora +35% y desplome de score -70 pts. Contracción masiva de -$5.24M MXN, desplome de aumentos al 0.36% y activación de bloqueos temporales en el 55.7% de la cartera.
- **Pestaña 7 en la Plataforma Web (`src/app/dashboard.py`):**
  - "⚡ Pruebas de Estrés Masivo & SLA": Selector interactivo de lotes de estrés, gráficas dinámicas de Throughput vs. Volumen y Latencia vs. Volumen en Plotly.
  - Panel comparativo de choques macroeconómicos con tarjetas de impacto monetario y gráfica de barras agrupada.
- **2 Pruebas Unitarias Automatizadas Adicionales en Pytest:** Cobertura de la suite de benchmark y de los choques macroeconómicos (`tests/test_rules_engine.py`), elevando la batería final a **19 pruebas unitarias (100% exitosas)**.
- **Cierre Integral de Residencia Profesional:** Alcance del 100% de los objetivos estipulados en la División de Informática del TESE.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Garantía de Alta Disponibilidad y Resiliencia en Producción:** Un motor financiero no puede degradar sus tiempos de respuesta ni sufrir desbordamientos de memoria (*out-of-memory errors*) durante picos mensuales de facturación. El benchmark confirma que la solución puede procesar la cartera completa de una entidad mediana en menos de 2 segundos.
- **Blindaje Patrimonial en Ciclos Recesivos:** Los lineamientos de Basilea III y la CNBV exigen comprobar que las políticas algorítmicas respondan de manera contra-cíclica amortiguando el impacto crediticio. El simulador comprueba matemáticamente que el motor desactiva automáticamente las ofertas de crédito ante perturbaciones sistémicas, preservando la liquidez y las reservas de capital de la institución.

---

## [2.5.0] - Semana 3 (Octubre 2026) — Reporting Regulatorio Oficial (PDF & Excel Corporativo)
### 🚀 Agregado (New Features)
- **Módulo `src/engine/reporter.py`:** Generador automatizado de informes ejecutivos en memoria para comités de riesgo y control normativo.
- **Dictamen Oficial en Formato PDF (`generate_pdf_audit_report`):**
  - Implementación con ReportLab utilizando `NumberedCanvas` (paginación "Página X de Y", membrete TESE y encabezados de auditoría).
  - Bloque de metadata de trazabilidad con folio único `execution_id`, timestamp UTC y sello criptográfico SHA-256 de los datos decididos.
  - Tabla de impacto financiero consolidado (Límite previo, saldo insoluto, nuevo límite, delta neto en MXN y porcentaje de variación).
  - Tabla de distribución de decisiones estratégicas, reglas gatillo y exposición neta por política.
  - Tabla de monitoreo prospectivo IFRS 9 Stage 2 (semáforos EWS: Verde, Amarillo, Naranja, Rojo y acciones operativas).
  - Muestra testigo de auditoría (*Audit Trail Sampling*) con cuentas representativas de mayor impacto.
  - Bloque formal de dictamen técnico y firmas de conformidad (Residente y Coordinación de Residencia Profesional TESE).
- **Cuaderno Contable y de Riesgo en Excel (.xlsx) Multi-Hoja (`generate_excel_audit_workbook`):**
  - Implementación con OpenPyXL estructurado en 4 hojas de trabajo profesionales:
    1. `Resumen_Ejecutivo`: Metadatos, tabla de KPIs financieros con formato de moneda `$#,##0.00` y tabla de distribución por decisión.
    2. `Alertas_Tempranas_EWS`: Métricas por nivel de riesgo y Matriz de Anticipación Cruzada (EWS vs. Decisión).
    3. `Cartera_Decidida`: Detalle íntegro de contratos auditados con formato condicional corporativo por decisión, auto-filtros y formatos numéricos especializados.
    4. `Log_Auditoria`: Bitácora inmutable de auditoría con hash SHA-256 y certificación de cumplimiento normativo.
  - Auto-ajuste dinámico de ancho de columnas y estilos corporativos navy blue (`#0F172A`).
- **Integración de Descargas en la Plataforma Web (`src/app/dashboard.py`):**
  - Incorporación en la pestaña 5 de botones dedicados para descarga directa de informes oficiales en PDF y Excel `.xlsx`.
  - Mantenimiento de exportación secundaria de datos crudos (CSV plano y JSON de auditoría).
- **2 Pruebas Unitarias Automatizadas Adicionales en Pytest:** Cobertura de integridad del flujo de exportación PDF y validación de estructura multi-hoja en Excel (`tests/test_rules_engine.py`), elevando la batería a 17 pruebas unitarias (100% exitosas).

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Exigencia de Valor Probatorio y Gobierno de Datos:** En la banca real y ante inspecciones de la Comisión Nacional Bancaria y de Valores (CNBV) o auditorías de Basilea, no es admisible presentar únicamente paneles web efímeros. Se requiere la generación de **evidencias documentales formales con sello de tiempo, foliado único e inmutabilidad criptográfica**.
- **Eficiencia Operativa para Comités Directivos:** Los comités de riesgo y crédito demandan tanto informes sintéticos de lectura ejecutiva (PDF de 2-3 páginas con dictamen) como libros contables analíticos (Excel multi-hoja) para conciliaciones contables y cálculo de provisiones IFRS 9. La automatización de estos entregables ahorra días de trabajo manual a las células de riesgo.

---

## [2.0.0] - Semana 2 (Octubre 2026) — Alertas Tempranas y Detección Proactiva de Estrés
### 🚀 Agregado (New Features)
- **Módulo `src/engine/early_warning.py`:** Implementación del motor de Alertas Tempranas (`EarlyWarningSystem`) y catálogo formal de definiciones `EWI_CATALOG`.
- **4 Indicadores Heurísticos de Estrés Financiero (EWIs):**
  - `FLAG_EWI_USO`: Detección de apalancamiento crítico (utilización $\ge 85\%$).
  - `FLAG_EWI_MINIMOS`: Detección de fatiga de liquidez ($\ge 2$ pagos mínimos consecutivos).
  - `FLAG_EWI_MORA_INCIPIENTE`: Detección de *roll-forward* temprano ($1 \le \text{Mora} < 30$ días con $M_1 \ge M_2$).
  - `FLAG_EWI_VULNERABILIDAD`: Antecedentes de fragilidad presupuestal ($\ge 1$ sobregiro en últimos 6 meses o reestructura previa).
- **Semáforo Preventivo Graduado:** Asignación automática de los niveles *VERDE_NORMAL*, *AMARILLO_VIGILANCIA*, *NARANJA_MODERADO* y *ROJO_CRITICO*.
- **Acciones Preventivas Estandarizadas:** Dictámenes automáticos de mitigación (`BLOQUEO_PREVENTIVO_Y_CONTACTO_RETENCION`, `REDUCIR_LINEA_Y_RESTRINGIR_SOBREGIROS`, `CONGELAR_OFERTAS_Y_RECORDATORIO_PREVENTIVO`, `MONITOREO_ESTANDAR_SIN_RESTRICCION`).
- **Pestaña 3 en Streamlit ("🚨 Alertas Tempranas - EWS"):**
  - 4 Tarjetas KPI Fintech con participación porcentual del semáforo.
  - Gráfica de dona interactiva con código cromático normativo.
  - Histograma horizontal de frecuencia de indicadores EWIs activados.
  - **Matriz de Anticipación Cruzada:** Tabla cruzada bidimensional entre Nivel EWS y Decisión de Política Tradicional.
  - Padrón filtrable de cuentas bajo vigilancia con exportación de registros.
- **Enriquecimiento del Expediente 360° (Tab 4):** Badge de riesgo EWS y panel de 4 pastillas diagnósticas (*chips*) en tiempo real por cliente inspeccionado.
- **3 Pruebas Unitarias Automatizadas en Pytest:** Cobertura de condiciones individuales, agregación de semáforos y generación de métricas (`tests/test_rules_engine.py`), elevando la batería a 15 pruebas (100% exitosas).

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Alineación con Estándares IFRS 9 / Basilea III:** La normativa contable internacional castiga a las entidades bancarias que reservan capital de forma tardía. Exige identificar activamente el **Incremento Significativo del Riesgo de Crédito (SICR - Stage 2)**.
- **Superación de Políticas Reactivas:** Las políticas tradicionales esperan pasivamente a que un cliente acumule mora severa ($\ge 60$ o $90$ días) para recién reducir líneas o cancelar tarjetas, momento en el cual la probabilidad de recuperación desciende a menos del 25%.
- **Capacidad de Anticipación Comprobada:** En la cartera base de 2,500 cuentas, la matriz de anticipación descubrió a **331 clientes en estrés financiero activo (271 en Naranja y 60 en Rojo)** que el motor previo clasificaba como "normales" en `MANTENER_CONDICIONES_ACTUALES`. El EWS permite congelar sobregiros y contactar a estos clientes semanas antes de que incurran en impago formal.

---

## [1.5.0] - Semana 1 (Octubre 2026) — Experimentación Estratégica Champion/Challenger
### 🚀 Agregado (New Features)
- **Módulo `src/engine/champion_challenger.py`:** Clase `ChampionChallengerSimulator` para división estocástica de tráfico A/B y simulación paralela contrafactual (*What-If Analysis*).
- **Matriz Bidimensional de Límites por Deciles (`PolicyParameters.habilitar_matriz_dinamica`):**
  - Incremento escalonado: Super Prime ($\ge 800$) $+35\%$, Prime Alto ($750-799$) $+25\%$, Prime Estándar ($720-749$) $+15\%$.
  - Reducción escalonada: Subprime Severo ($< 520$) al $50\%$, Subprime Moderado ($520-579$) al $65\%$.
  - Algoritmo de salvaguarda de sobregiro técnico: Límite protegido al $105\%$ del saldo insoluto.
- **Pestaña 6 en Streamlit ("🥊 Metodología Champion vs Challenger"):**
  - Selector de políticas retadoras preconfiguradas (*Challenger Conservador*, *Expansivo*, *Anti-Mora*).
  - Control deslizante interactivo de asignación porcentual de tráfico (50/50 a 95/5).
  - Gráfica de barras comparativa de distribución de decisiones entre Champion y Challenger.
- **Rediseño UI/UX Fintech Corporativo:**
  - Tipografía profesional (*Plus Jakarta Sans* y *JetBrains Mono*).
  - Tacómetro interactivo FICO en Plotly con 4 bandas de riesgo (*Subprime*, *Vulnerable*, *Moderado*, *Prime*).
  - Tarjetas de métricas tipo cápsula con elevación suave y micro-animaciones en *hover*.
- **2 Pruebas Unitarias Automatizadas en Pytest:** Validación de matriz de deciles y consistencia de KPIs de partición A/B (12 pruebas en total).

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Mitigación de Riesgo Operativo en Despliegue:** En la banca real y en herramientas corporativas tipo Experian PowerCurve, una entidad bancaria jamás implementa un cambio de política directamente sobre el 100% de su cartera. Un cambio imprevisto en los umbrales de score o corte de mora podría generar pérdidas por impago multimillonarias o provocar fuga masiva de clientes solventes por rechazos injustificados.
- **Optimización de Rentabilidad y Capital:** Aplicar incrementos o reducciones con un porcentaje estático plano (e.g. +25% general) desaprovecha el perfil de riesgo del cliente. Un cliente Super Prime amerita mayor apalancamiento (+35%) que uno Prime inicial (+15%), mientras que en reducciones se erradican los sobregiros técnicos artificiales que perjudican innecesariamente el historial crediticio del acreditado.

---

## [1.0.0] - Línea Base Inicial (Septiembre 2026) — Núcleo del Motor de Decisiones
### 🚀 Agregado (New Features)
- **Capa de Contratos y Calidad de Datos (`src/schema/account_schema.py`):** Esquema Pydantic para validación de tipos, rangos numéricos y detección de anomalías.
- **Pipeline de Ingeniería de Variables (`src/pipeline/feature_engineering.py`):** Cómputo vectorizado de ratios de uso de línea, morosidad acumulada y transiciones intermensuales.
- **Árbol Jerárquico de Prelación (`src/engine/rules.py` y `src/engine/strategy_manager.py`):**
  - Regla 1 (Prioridad 1): Knock-Out Severo (Mora $\ge 90$ días o reestructura con mora $\ge 30$ días).
  - Regla 2 (Prioridad 2): Contención Inmediata (*Roll-forward* creciente o uso crítico $\ge 95\%$ con mora $\ge 15$ días).
  - Regla 3 (Prioridad 3): Mitigación Preventiva (Score $< 580$ con uso $\ge 80\%$, o $\ge 4$ pagos mínimos consecutivos).
  - Regla 4 (Prioridad 4): Expansión Proactiva (Score $\ge 720$, 0 mora, uso $40-75\%$, antigüedad $\ge 12$ meses).
  - Regla 0 (Residual): Mantenimiento de condiciones actuales.
- **Módulo de Auditoría y Trazabilidad (`src/engine/audit.py`):** Generación de `execution_id` único, logs inmutables y códigos de razón (*Reason Codes*) estandarizados.
- **Generador de Cartera Bancaria Sintética (`src/data_generator.py`):** Simulación estocástica reproducible de 2,500 cuentas con distribuciones realistas de la banca mexicana.
- **Dashboard Analítico Base (`src/app/dashboard.py`):** Visualizaciones de impacto financiero, cartera decidida y descarga de reportes en CSV y JSON.
- **10 Pruebas Unitarias Automatizadas en Pytest:** Verificación estricta de condiciones de frontera y no-colisión de reglas.

### 💡 Racional Técnico y Financiero (¿Por qué se agregó?)
- **Sustitución de Hojas de Cálculo Vulnerables:** En muchas instituciones financieras menores, la administración de cartera se realiza manualmente mediante macros de Excel, carentes de gobierno de datos, trazabilidad y auditabilidad regulatoria ante la CNBV.
- **Determinismo y Eficiencia:** La arquitectura modular en capas desacopladas garantiza que una cartera de 2,500 cuentas se evalúe de manera determinística, auditable y en menos de un segundo.
