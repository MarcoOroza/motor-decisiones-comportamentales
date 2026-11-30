# Motor de Decisiones Comportamentales para Riesgo de Crédito
## (Arquitectura Basada en Experian PowerCurve Strategy Management)

**Proyecto de Residencia Profesional**  
- **Autor / Residente:** Marco Antonio Oroza Ortega  
- **Institución Académica:** Tecnológico de Estudios Superiores de Ecatepec (TESE)  
- **División Académica:** División de Informática  
- **Versión:** 5.0.0 (Cierre Definitivo Enterprise — Empaquetado Docker, 9 Pestañas y 28 Pruebas E2E)  
- **Despliegue Productivo en la Nube:** [https://motor-decisiones-marco.streamlit.app](https://motor-decisiones-marco.streamlit.app)  

---

## 📌 Descripción del Proyecto
Este sistema emula las capacidades clave de un **Motor de Decisiones de Estrategia Crediticia** (*PowerCurve Strategy Management*), especializado en la gestión del comportamiento de cartera (*Account Management* / Tarjetas de Crédito).

Reemplaza los métodos manuales y vulnerables en hojas de cálculo (Excel) mediante una arquitectura modular, auditable y determinística capaz de evaluar miles de contratos bancarios en segundos, asignando acciones estratégicas, códigos de razón (*Reason Codes*) y explicabilidad de factores (*Explainable AI - XAI*) conforme a normativas de la CNBV (Circular Única de Bancos Art. 65), Basilea III/IV y la norma IFRS 9.

---

## 🏗️ Arquitectura del Sistema
El prototipo implementa una arquitectura en capas desacopladas (Clean Architecture / DDD):
1. **`src/schema/account_schema.py`:** Contratos y validación de tipos con Pydantic y Pandas.
2. **`src/pipeline/feature_engineering.py`:** Cálculo de variables comportamentales (ratios de utilización, roll rates de mora intermensual, deltas).
3. **`src/engine/rules.py`:** Implementación formal de las 4 políticas de riesgo (Knock-out, Contención, Mitigación, Expansión) y Matriz Dinámica por Deciles.
4. **`src/engine/strategy_manager.py`:** Orquestador de prelación jerárquica (*Precedence Tree*) para evitar colisiones lógicas.
5. **`src/engine/champion_challenger.py`:** Simulador de A/B Testing crediticio y partición estocástica de cartera.
6. **`src/engine/early_warning.py`:** Sistema de Alertas Tempranas (EWS) con 4 indicadores de estrés anticipado (IFRS 9 Stage 2).
7. **`src/engine/reporter.py`:** Generador automatizado de informes de auditoría en PDF formal (ReportLab) y libro contable en Excel .xlsx multi-hoja (OpenPyXL).
8. **`src/engine/stress_testing.py`:** Suite de pruebas de estrés masivo (hasta 100,000 contratos a 59,384 ops/s) y análisis de sensibilidad macroeconómica.
9. **`src/engine/explainability.py`:** Motor de Explicabilidad Algorítmica (XAI), atribución local ponderada, gráficos Waterfall y rutas de rehabilitación prescriptivas.
10. **`src/engine/raroc_ifrs9.py`:** Motor actuarial y financiero para cálculo de Pérdida Esperada IFRS 9 ($PD \times LGD \times EAD$), Etapas 1-3 y Rentabilidad Ajustada por Riesgo (RAROC).
11. **`src/engine/fraud_detection.py`:** Escudo Anti-Fraude con 4 reglas sintomáticas (Bust-Out, Velocidad/Card Testing, Salto de Ticket y Account Takeover).
12. **`src/engine/audit.py`:** Generador del log inmutable de auditoría para comités de riesgo.
13. **`src/app/dashboard.py`:** Dashboard analítico e interactivo en Streamlit con 9 pestañas ejecutivas, velocímetro FICO, expediente 360°, XAI, simulador RAROC/IFRS 9 y escudo anti-fraude.
14. **`tests/test_rules_engine.py`:** Batería de 28 pruebas unitarias, de estrés e integración E2E con Pytest (100% exitosas).
15. **`Dockerfile` & `docker-compose.yml`:** Empaquetado Enterprise con usuario sin privilegios y *Healthcheck* para despliegue *On-Premises*.

---

## 🚀 Guía de Puesta en Marcha

### 1. Activar el Entorno Virtual
En la terminal de PowerShell dentro de la carpeta del proyecto:
```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Ejecutar la Suite de Pruebas Unitarias
Para validar que el motor cumple todas las reglas, condiciones frontera, matriz de deciles, alertas tempranas, pruebas de estrés y módulo XAI:
```powershell
.\.venv\Scripts\pytest.exe -v
```

### 3. Iniciar el Dashboard Interactivo (Streamlit)
Para abrir la interfaz gráfica ejecutiva en el navegador local:
```powershell
.\.venv\Scripts\streamlit.exe run src/app/dashboard.py
```
El panel se abrirá automáticamente en `http://localhost:8501`.

---

## 📊 Reglas de Negocio, Sistema de Alertas (EWS) y Explicabilidad (XAI)

| Prioridad | Módulo / Regla | Condición Lógica Clave | Acción Resultante | Código de Razón / XAI Driver |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Knock-out Severo** | Mora $M1 \ge 90$ días o Reestructura con $M1 \ge 30$ días | `CANCELAR_LINEA_Y_ENVIO_COBRANZA` (Límite = $0.0) | `RC_DEFAULT_SEVERO_IFRS9` |
| **2** | **Contención Inmediata** | Mora creciente $M1 \ge 30$ y $M1 > M2$, o Uso $\ge 95\%$ con mora $\ge 15$ d | `BLOQUEO_TEMPORAL_LINEA` (Tarjeta suspendida) | `RC_DETERIORO_MORA_ROLLFORWARD_CRITICO` |
| **3** | **Mitigación Preventiva** | Score $< 580$ con Uso $\ge 80\%$, o $\ge 4$ mínimos con Score $< 620$ | `REDUCIR_LINEA_PREVENTIVA` (Reducción escalonada) | `RC_ESTRES_FINANCIERO_PAGOS_MINIMOS_PERSISTENTES` |
| **4** | **Expansión Proactiva** | Score $\ge 720$, 0 mora, Uso 40-75%, Antigüedad $\ge 12$m, 0 sobregiros | `INCREMENTAR_LINEA_PROACTIVO` (Matriz +15% a +35%) | `RC_CLIENTE_PRIME_EXCELENTE_HISTORIAL` |
| **5** | **Mantenimiento** | Comportamiento dentro de tolerancia estándar | `MANTENER_CONDICIONES_ACTUALES` (Sin cambio) | `RC_PERFIL_DENTRO_DE_TOLERANCIA_ESTANDAR` |
| **EWS** | **Alertas Tempranas** | 4 EWIs (Uso $\ge 85\%$, $\ge 2$ mínimos, mora 1-29d, sobregiros) | Semáforos Verde, Amarillo, Naranja, Rojo | Acciones preventivas IFRS 9 Stage 2 |
| **XAI** | **Explicabilidad Local** | Descomposición de factores (Mora, Uso, Score, Mínimos, Sobregiros) | Atribución Waterfall y Ruta Prescriptiva | Cumplimiento CNBV CUB Art. 65 / Basilea |

---

## 📁 Estructura del Repositorio
```text
Proyecto Residencias/
├── 01_Documentacion_Tecnica_Conceptual.md  # Reporte técnico conceptual (Fase 1)
├── 02_Avance_Metodologico_e_Implementaciones.md # Reporte de avance semanal 1
├── 03_Avance_Metodologico_Semanal_2.md     # Reporte de avance semanal 2 (EWS)
├── 04_Avance_Metodologico_Semanal_3.md     # Reporte de avance semanal 3 (Reporting Oficial PDF/Excel)
├── 05_Avance_Metodologico_Semanal_4.md     # Reporte de avance semanal 4 (Estrés Masivo 100k & SLA)
├── 06_Avance_Metodologico_Semanal_5.md     # Reporte de avance semanal 5 (Explicabilidad XAI & CNBV)
├── CHANGELOG.md                            # Bitácora histórica de versiones
├── README.md                               # Manual técnico y de ejecución
├── requirements.txt                        # Dependencias del proyecto
├── data/
│   ├── raw/cartera_clientes_simulada.csv   # Cartera sintética de 2,500 cuentas
│   └── processed/                          # Almacén de decisiones y auditorías
├── src/
│   ├── data_generator.py                   # Generador de poblaciones bancarias
│   ├── schema/account_schema.py            # Contratos de datos Pydantic
│   ├── pipeline/feature_engineering.py     # Ratios y deltas comportamentales
│   ├── engine/
│   │   ├── rules.py                        # Reglas y políticas parametrizables
│   │   ├── strategy_manager.py             # Árbol de prelación
│   │   ├── champion_challenger.py          # Simulador Champion/Challenger (A/B testing)
│   │   ├── early_warning.py                # Sistema de Alertas Tempranas (EWS)
│   │   ├── reporter.py                     # Reportes en PDF y Excel corporativo
│   │   ├── stress_testing.py               # Benchmark de escalabilidad y estrés
│   │   ├── explainability.py               # Motor de Explicabilidad Algorítmica (XAI)
│   │   └── audit.py                        # Trazabilidad y métricas
│   └── app/dashboard.py                    # Interfaz Streamlit Fintech con 7 pestañas
└── tests/
    └── test_rules_engine.py                # 22 pruebas unitarias con Pytest (100% pass)
```
