# REPORTE DE AVANCE METODOLÓGICO SEMANAL — SEMANA 8 (CIERRE DEFINITIVO)
## Proyecto de Residencia Profesional: Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito (Arquitectura Basada en Experian PowerCurve Strategy Management)

---

### DATOS GENERALES DEL PROYECTO Y RESIDENTE
* **Institución Educativa:** Tecnológico de Estudios Superiores de Ecatepec (TESE)
* **División Académica:** División de Ingeniería en Sistemas Computacionales e Informática
* **Nombre del Residente:** Marco Antonio Oroza Ortega
* **Número de Control / Matrícula:** 202110254
* **Programa Académico:** Ingeniería Informática
* **Periodo de Reporte:** Semana 8 (Cierre Definitivo Enterprise / Evaluación 3er Parcial) — Noviembre de 2026
* **Repositorio de Código (GitHub):** [MarcoOroza/motor-decisiones-comportamentales](https://github.com/MarcoOroza/motor-decisiones-comportamentales)
* **Despliegue Productivo en la Nube (Streamlit Cloud):** [https://motor-decisiones-marco.streamlit.app](https://motor-decisiones-marco.streamlit.app)
* **Versión Final del Sistema:** `v5.0.0` (Empaquetado Docker Enterprise, Integración E2E y Cierre Integral del Proyecto)

---

## 0. GUÍA RÁPIDA DE COMPRENSIÓN DEL PROYECTO (PARA LECTORES SIN CONTEXTO PREVIO)

> [!NOTE]
> **Propósito de esta sección:** Esta guía introductoria permite que cualquier docente, sinodal, evaluador o lector externo sin conocimientos técnicos o financieros previos comprenda de forma clara, rápida y completa qué problema resuelve todo este proyecto, cómo opera su lógica y qué se entregó en esta **Semana 8 de cierre**.

```
                      ARQUITECTURA INTEGRAL DEL MOTOR EN UN VISTAZO
                      
 ┌──────────────────────┐      ┌──────────────────────────────────┐      ┌────────────────────────┐
 │   CARTERA CREDITICIA │      │   MOTOR ENTERPRISE (v5.0.0)      │      │  ENTREGABLES DE VALOR  │
 │   2,500 - 100,000    │ ───► │ 1. Reglas Jerárquicas (R1-R4/R0) │ ───► │ • Límites Optimizados  │
 │   Tarjetas de Crédito│      │ 2. Alertas Tempranas (EWS)       │      │ • PDF/Excel SHA-256    │
 │   (CSV / Sintética)  │      │ 3. Explicabilidad (XAI CNBV)     │      │ • Ahorro EL & RAROC    │
 └──────────────────────┘      │ 4. IFRS 9 (PD/LGD/EAD) & RAROC   │      │ • Bloqueo Anti-Fraude  │
                               │ 5. Escudo Anti-Fraude Transac.   │      │ • Contenedor Docker    │
                               └──────────────────────────────────┘      └────────────────────────┘
```

### 0.1 ¿Qué problema resuelve este proyecto en el mundo real?
En los bancos, administrar mes con mes a miles de tarjetahabientes (decidir a quién subirle el límite, a quién recortárselo, a quién bloquearle la tarjeta por riesgo o fraude, y a quién enviarlo a cobranza) se hacía tradicionalmente en enormes hojas de cálculo manuales en Excel. Eso generaba errores humanos graves, lentitud de días o semanas, opacidad ante el cliente y vulnerabilidad frente a auditorías de la autoridad financiera (CNBV).

**La solución desarrollada:** Este proyecto es un **software empresarial automatizado, auditable y contenerizado en Python** que evalúa hasta **100,000 contratos en 1.68 segundos** usando reglas matemáticas estrictas, detecta riesgos con anticipación, explica el porqué de cada decisión en lenguaje ciudadano, mide la rentabilidad financiera real y protege las cuentas contra clonación y fraude.

---

### 0.2 La Analogía Médica Completa (Todo el Sistema en 4 Roles)
Para comprender los distintos módulos del software sin tecnicismos bancarios, imaginemos que es una **Clínica Inteligente de Salud Financiera**:
1. **El Médico de Urgencias (Reglas de Decisión y Prelación):** Revisa los "signos vitales" del cliente (uso de tarjeta, días de mora, score FICO) y toma 1 de 5 decisiones sin equivocarse: Cancelación ($R_1$), Bloqueo Temporal ($R_2$), Reducción Preventiva ($R_3$), Incremento Prime ($R_4$) o Mantenimiento ($R_0$).
2. **El Monitor de Alerta Temprana (EWS - Semana 2):** Detecta síntomas sutiles semanas antes de que el paciente sufra un infarto financiero (por ejemplo, pagar solo el mínimo varios meses seguidos).
3. **El Médico Transparente y su Receta (XAI - Semana 5):** Le explica al paciente en palabras sencillas por qué se tomó la medida y cuánto dinero exacto debe abonar para sanar su historial.
4. **El Contador y el Sistema Inmunológico (IFRS 9 / RAROC y Anti-Fraude - Semanas 6 y 7):** Calcula cuánto dinero ahorró el hospital evitando pérdidas futuras y bloquea al instante intentos de robo de identidad o clonación de tarjetas.

---

### 0.3 ¿Qué se agregó específicamente en la Semana 8? (La "Caja Blindada" para llevarlo a cualquier Banco)
Imagine que ya construimos esta clínica perfecta, pero ahora necesitamos instalarla idéntica en los servidores privados de un banco sin que falle por diferencias de sistema operativo, versiones de Python o falta de librerías.

En la **Semana 8**, empaquetamos todo el proyecto dentro de un **Contenedor Docker Enterprise**:
* Funciona como una **"caja sellada y estandarizada"** que incluye el sistema, sus librerías exactas, reglas de seguridad (usuario sin privilegios de administrador) y un sensor de salud automático (*Healthcheck*).
* Con un solo comando (`docker compose up`), cualquier banco o evaluador puede levantar la plataforma completa de 9 pestañas en su propia computadora o servidor privado en minutos, y correr las **28 pruebas automáticas de calidad** sin configurar nada manualmente.

---

## 1. INTRODUCCIÓN Y CONTEXTO DE LA SEMANA 8 (CIERRE DEFINITIVO)

Con la culminación de la **Semana 8**, el proyecto alcanza su versión de producción **`v5.0.0`**, completando integralmente tanto la fase base de Residencia Profesional como la totalidad de los módulos avanzados de la **Fase Enterprise** correspondientes al **Tercer Parcial**.

En ingeniería de software orientada al sector financiero (*FinTech / Banking Infrastructure*), entregar código fuente funcional en un repositorio no es suficiente para su adopción en entornos corporativos. Los bancos exigen **empaquetado reproducible, aislamiento de dependencias, endurecimiento de seguridad (*hardening*) y verificación automatizada de extremo a extremo (E2E)**.

Por ello, los objetivos específicos de esta semana de cierre fueron:
1. Diseñar e implementar la infraestructura como código mediante **`Dockerfile`**, **`docker-compose.yml`** y **`.dockerignore`**.
2. Aplicar principios de seguridad bancaria en contenedores (ejecución con usuario no-root `appuser` y monitoreo automático `HEALTHCHECK`).
3. Programar pruebas finales de **integración de extremo a extremo (E2E)** que conectan simultáneamente los 8 módulos del motor y validan la integridad de los artefactos Docker (`test_end_to_end_enterprise_pipeline_all_modules` y `test_deployment_artifacts_exist`).
4. Consolidar la bitácora histórica (`CHANGELOG.md`), manual técnico (`README.md`) y la plataforma en vivo en Streamlit Cloud (`v5.0.0`).

---

## 2. ARQUITECTURA DE CONTENEDORES DOCKER Y SEGURIDAD *ON-PREMISES*

### 2.1 Diseño del `Dockerfile`
La imagen fue construida sobre **`python:3.11-slim`** buscando minimizar la superficie de ataque y el peso final del contenedor:

* **Optimización de Capas:** Se copia primero `requirements.txt` e instalan dependencias (`pip install --no-cache-dir`) antes de copiar `src/`, maximizando el aprovechamiento de la caché de compilación ante cambios de código.
* **Principio de Mínimo Privilegio (`USER appuser`):** Siguiendo estándares de ciberseguridad bancaria (PCI-DSS / CIS Docker Benchmark), el proceso de Streamlit nunca se ejecuta como `root`. Se crea un usuario dedicado sin privilegios administrativos (`appuser`) propietario exclusivo de `/app`.
* **Sonda de Salud (`HEALTHCHECK`):** Cada 30 segundos el demonio de Docker consulta `http://localhost:8501/_stcore/health` para certificar disponibilidad continua y reiniciar automáticamente en caso de degradación.

### 2.2 Orquestación con `docker-compose.yml` y `.dockerignore`
* **`powercurve-engine`:** Servicio principal expuesto en el puerto `8501`, con persistencia de volumen en `./data:/app/data` y política de reinicio `unless-stopped`.
* **`test-suite` (Perfil `test`):** Contenedor efímero que permite ejecutar `docker compose --profile test run --rm test-suite` para validar las **28 pruebas de Pytest** en un entorno limpio de Integración Continua (CI/CD).
* **`.dockerignore`:** Excluye `.venv/`, `.git/`, cachés, documentos `.docx`/`.pdf` y reportes locales, garantizando una imagen limpia y libre de artefactos innecesarios.

---

## 3. IMPLEMENTACIONES TÉCNICAS Y VALIDACIÓN FINAL (28 PRUEBAS E2E)

Se incorporaron las últimas dos pruebas en `tests/test_rules_engine.py`, validando la integración completa de toda la plataforma:

```powershell
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\marco\OneDrive\Documents\Proyecto Residencias
collected 28 items

tests/test_rules_engine.py::test_rule_1_knockout_mora_90 PASSED                 [  3%]
...
tests/test_rules_engine.py::test_explainability_portfolio_batch PASSED          [ 78%]
tests/test_rules_engine.py::test_raroc_ifrs9_individual_stages_and_el PASSED    [ 82%]
tests/test_rules_engine.py::test_raroc_ifrs9_portfolio_summary PASSED           [ 85%]
tests/test_rules_engine.py::test_fraud_detection_individual_patterns PASSED     [ 89%]
tests/test_rules_engine.py::test_fraud_detection_portfolio_summary PASSED       [ 92%]
tests/test_rules_engine.py::test_end_to_end_enterprise_pipeline_all_modules PASSED [ 96%]
tests/test_rules_engine.py::test_deployment_artifacts_exist PASSED              [100%]

============================= 28 passed in 4.16s ==============================
```

* **`test_end_to_end_enterprise_pipeline_all_modules`:** Ejecuta en cadena ininterrumpida: Validación Pydantic $\rightarrow$ Ingeniería de Variables $\rightarrow$ Motor de Prelación $\rightarrow$ Alertas Tempranas EWS $\rightarrow$ Explicabilidad XAI $\rightarrow$ Modelo Actuarial IFRS 9 / RAROC $\rightarrow$ Escudo Anti-Fraude $\rightarrow$ Exportación Oficial PDF y Excel `.xlsx`, certificando cero valores nulos y consistencia total.
* **`test_deployment_artifacts_exist`:** Valida la existencia y directivas críticas de seguridad (`FROM python:3.11-slim`, `USER appuser`, `EXPOSE 8501`, `HEALTHCHECK`) en `Dockerfile`, `docker-compose.yml`, `.dockerignore` y `requirements.txt`.

---

## 4. BALANCE FINAL DEL SISTEMA COMPLETO (`v5.0.0`)

Al concluir las 8 semanas de desarrollo metodológico, la plataforma consolidada ofrece **9 pestañas ejecutivas** respaldadas por **10 módulos desacoplados en Python**:

| Pestaña del Dashboard | Módulo(s) Subyacente(s) | Capacidad Entregada y Métrica Certificada |
| :--- | :--- | :--- |
| **1. 📊 Resumen Ejecutivo y KPIs** | `strategy_manager.py`, `audit.py` | Evaluación determinística de cartera, variación de exposición neta y distribución de 5 reglas. |
| **2. ⚙️ Matriz de Transición & Riesgo** | `rules.py`, `feature_engineering.py` | Matriz dinámica por deciles FICO (+15% a +35% expansión; protección 105% del saldo). |
| **3. 🚨 Alertas Tempranas (EWS)** | `early_warning.py` | 4 indicadores prospectivos IFRS 9 Stage 2 y semáforos anticipados (30-60 días de ventaja). |
| **4. 🔍 Expediente y Auditoría 360°** | `explainability.py`, `dashboard.py` | Velocímetro Gauge FICO, gráfico **Waterfall XAI**, Derecho a la Explicación CNBV y ruta de rehabilitación. |
| **5. 📁 Cartera Decidida & Logs** | `reporter.py` | Tabla auditable con factores XAI y descarga oficial en **PDF (SHA-256)** y **Excel `.xlsx` (4 hojas)**. |
| **6. 🥊 Champion vs Challenger** | `champion_challenger.py` | Simulador A/B Testing estocástico y análisis *What-If* sin riesgo operativo. |
| **7. ⚡ Pruebas de Estrés Masivo & SLA** | `stress_testing.py` | **100,000 contratos en 1.68 s (59,384 ops/s, 16.8 µs latencia)** y simulación de crisis macroeconómicas. |
| **8. 💰 Rentabilidad RAROC & IFRS 9** | `raroc_ifrs9.py` | Cálculo de $PD, LGD, EAD, EL$ (**\$550,804 MXN ahorrados en reservas**) y RAROC (+142.78% en Prime). |
| **9. 🛡️ Escudo Anti-Fraude** | `fraud_detection.py` | Detección de Bust-Out, Velocidad, Ticket Spike y ATO (**\$11.62M MXN protegidos**). |

---

## 5. BITÁCORA ACUMULADA COMPLETA (VERSIONES `v1.0.0` A `v5.0.0`)

| Versión | Semana | Hito Metodológico Principal | Impacto Cuantitativo / Normativo |
| :---: | :---: | :--- | :--- |
| **v1.0.0** | Base | Arquitectura limpia, contratos Pydantic y 4 reglas jerárquicas + residual. | Eliminación del 100% de dependencia manual en hojas Excel. |
| **v1.5.0** | Semana 1 | Simulador *Champion / Challenger* y Matriz Bidimensional FICO. | Control estocástico de despliegue y dimensionamiento gradual. |
| **v2.0.0** | Semana 2 | Sistema de Alertas Tempranas (EWS) e IFRS 9 Stage 2. | Detección anticipada de estrés financiero (4 EWIs). |
| **v2.5.0** | Semana 3 | Reporting oficial inmutable PDF (ReportLab + SHA-256) y Excel OpenPyXL. | Trazabilidad probatoria ante comités de crédito y auditores. |
| **v3.0.0** | Semana 4 | Pruebas de Estrés Masivo (100k cuentas) y Choques Macroeconómicos. | Escalabilidad lineal $\mathcal{O}(N)$ certificada a 59,384 ops/s. |
| **v3.5.0** | Semana 5 | Explicabilidad Algorítmica (XAI), *Waterfall* y Derecho a la Explicación. | Cumplimiento CNBV Art. 65 y Basilea III Pilar 2 (*White-Box*). |
| **v4.0.0** | Semana 6 | Optimización Financiera RAROC y Pérdida Esperada IFRS 9 ($PD/LGD/EAD$). | Ahorro neto de **\$550,804.26 MXN** en reservas preventivas. |
| **v4.5.0** | Semana 7 | Escudo Anti-Fraude Transaccional (Bust-Out, Card Testing, Ticket, ATO). | Resguardo operativo de **\$11,628,000.00 MXN** en líneas activas. |
| **v5.0.0** | **Semana 8 (Cierre)** | **Empaquetado Docker Enterprise y Suite E2E de 28 Pruebas.** | **Portabilidad *On-Premises* segura y 100% de objetivos cumplidos.** |

---

## 6. CONCLUSIONES FINALES Y FIRMAS DE AVAL INSTITUCIONAL

El **Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito** concluye formalmente su ciclo de desarrollo incremental demostrando que es viable construir, desde la ingeniería informática, una plataforma financiera de nivel empresarial (*Enterprise-Grade*) que unifica:
1. **Rigor Algorítmico y Velocidad:** Procesamiento vectorial $\mathcal{O}(N)$ capaz de evaluar decenas de miles de contratos por segundo.
2. **Transparencia y Cumplimiento Normativo:** Explicabilidad local (XAI), códigos de razón y sellos criptográficos SHA-256 alineados con CNBV, Basilea III e IFRS 9.
3. **Rentabilidad y Seguridad Integral:** Optimización actuarial de reservas ($EL$), rentabilidad ajustada por riesgo (RAROC), detección preventiva anti-fraude y empaquetado portable en contenedores Docker.

<br><br>

```
_____________________________________________          _____________________________________________
        Marco Antonio Oroza Ortega                                Asesor Académico / Revisor
                 Residente                                         División de Informática
    Tecnológico de Estudios Superiores de Ecatepec          Tecnológico de Estudios Superiores de Ecatepec
```
