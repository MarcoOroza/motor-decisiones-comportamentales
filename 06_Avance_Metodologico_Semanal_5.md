# REPORTE DE AVANCE METODOLÓGICO SEMANAL — SEMANA 5
## Proyecto de Residencia Profesional: Prototipo de Motor de Decisiones Comportamentales para Riesgo de Crédito (Arquitectura Basada en Experian PowerCurve Strategy Management)

---

### DATOS GENERALES DEL PROYECTO Y RESIDENTE
* **Institución Educativa:** Tecnológico de Estudios Superiores de Ecatepec (TESE)
* **División Académica:** División de Ingeniería en Sistemas Computacionales e Informática
* **Nombre del Residente:** Marco Antonio Oroza Ortega
* **Número de Control / Matrícula:** 202110254
* **Programa Académico:** Ingeniería Informática
* **Periodo de Reporte:** Semana 5 (Fase Enterprise / Evaluación 3er Parcial) — Noviembre de 2026
* **Repositorio de Código (GitHub):** [MarcoOroza/motor-decisiones-comportamentales](https://github.com/MarcoOroza/motor-decisiones-comportamentales)
* **Despliegue Productivo en la Nube (Streamlit Cloud):** [https://motor-decisiones-marco.streamlit.app](https://motor-decisiones-marco.streamlit.app)
* **Versión del Sistema Alcanzada:** `v3.5.0` (Módulo de Explicabilidad Algorítmica XAI, Atribución Local de Riesgo y Derecho a la Explicación)

---

## 0. GUÍA RÁPIDA DE COMPRENSIÓN DEL PROYECTO (PARA LECTORES SIN CONTEXTO PREVIO)

> [!NOTE]
> **Propósito de esta sección:** Esta guía introductoria fue diseñada expresamente para que cualquier docente, evaluador, auditor o persona externa sin experiencia previa en el sector financiero o en la arquitectura del sistema pueda comprender con total claridad, en menos de 5 minutos, qué hace este software, por qué es imprescindible en el mundo real, cómo opera su lógica interna y qué avance específico se implementó durante esta semana.

```
                              EL FLUJO DEL MOTOR EN UN VISTAZO
                              
 ┌──────────────────────┐      ┌─────────────────────────┐      ┌────────────────────────┐
 │   2,500 CLIENTES     │      │   MOTOR AUTOMATIZADO    │      │  5 DECISIONES CLARAS   │
 │ (Tarjetas de Crédito)│ ───► │ (Reglas + EWS + XAI)    │ ───► │ (Límites, Bloqueos y   │
 │ Saldo, Pagos, Mora   │      │ Procesa en < 2 segundos │      │ Planes de Rehabilitar) │
 └──────────────────────┘      └─────────────────────────┘      └────────────────────────┘
```

### 0.1 ¿Qué problema resuelve este proyecto en el mundo real?
En las instituciones financieras, miles de personas utilizan tarjetas de crédito todos los días. Administrar mes con mes si a un cliente se le debe **aumentar el límite**, **disminuir la línea**, **bloquear temporalmente la tarjeta** o **cancelarla por no pagar** solía realizarse (y en muchas entidades aún se realiza) de forma manual mediante enormes hojas de cálculo en Excel. 

Este enfoque tradicional en hojas de cálculo acarrea severos problemas:
1. **Errores humanos y fórmulas rotas:** Un error en una celda de Excel puede congelar la tarjeta de un cliente excelente o autorizar créditos millonarios a una persona en quiebra.
2. **Lentitud operativa:** Analizar manualmente decenas de miles de clientes toma semanas de trabajo administrativo.
3. **Falta de auditoría y opacidad:** Cuando un cliente reclama el motivo por el cual le bajaron su límite de crédito, muchas veces la institución no puede explicar la causa exacta, violando las normativas de la Comisión Nacional Bancaria y de Valores (CNBV) y la Ley para la Transparencia Financiera.

**La solución desarrollada:** Este proyecto es un **software inteligente, automatizado y auditable** en Python que evalúa a miles de tarjetahabientes en cuestión de segundos, aplicando reglas matemáticas estrictas sin intervención humana subjetiva, protegiendo el dinero de la institución y garantizando que cada decisión tenga un motivo transparente y demostrable.

---

### 0.2 La Analogía Médica: ¿Cómo funciona este sistema?
Para entender el motor sin tecnicismos bancarios, imaginemos que este software funciona exactamente igual que un **Chequeo Médico Preventivo Automatizado**:

* **El Tarjetahabiente es el Paciente:** Cada mes acude a su revisión de salud financiera.
* **Las Variables de la Cuenta son los Signos Vitales:**
  * La *Presión Arterial* equivale al **Porcentaje de Uso de la Línea** (si la tarjeta está al 98% de su capacidad, el cliente está sufriendo hipertensión financiera).
  * La *Temperatura Corporal* equivale a los **Días de Atraso en el Pago (Mora)** (si tiene 0 días está sano; si tiene 30 o 90 días tiene fiebre severa).
  * El *Historial Clínico General* equivale al **Score FICO** (calificación de 300 a 850 puntos).
* **El Motor de Decisiones es el Médico Especialista:** Revisa los signos vitales bajo un estricto protocolo de triaje médico (árbol de reglas jerárquicas).
* **Las Acciones del Sistema son los Tratamientos Clínicos:** Si el paciente está en paro cardíaco (mora crítica de 90 días), el médico no le receta vitaminas ni le da crédito; entra a terapia intensiva (cancelación y cobranza). Si el paciente está sumamente atlético y sano (score alto, cero atrasos), se le otorga un reconocimiento y mayor capacidad de ejercicio (aumento de línea).

---

### 0.3 Las 5 Decisiones posibles que toma el sistema
Cada cuenta evaluada por el motor recibe una (y solo una) de las siguientes cinco determinaciones:

| Prioridad | Nombre de la Decisión | Explicación en Lenguaje Cotidiano | Acción sobre la Tarjeta | ¿Cuándo se Aplica? |
| :---: | :--- | :--- | :--- | :--- |
| **1 (Máxima)** | **Cancelación y Cobranza (Knock-out)** | *"El caso es de gravedad extrema."* | El límite pasa a **\$0.00 MXN** y el contrato se turna a abogados/cobranza. | Mora $\ge 90$ días o cliente reestructurado que volvió a incumplir ($\ge 30$ días). |
| **2** | **Bloqueo Temporal (Contención)** | *"Pausa preventiva por deterioro rápido."* | Se suspende la tarjeta temporalmente para que no siga gastando. | Mora que viene empeorando mes con mes ($\ge 30$ días) o tarjeta al tope ($\ge 95\%$) con mora activa. |
| **3** | **Reducción de Línea (Mitigación)** | *"Ajuste para proteger al cliente del sobreendeudamiento."* | Se recorta el límite de crédito (por ejemplo, de \$50,000 a \$30,000 MXN). | Score bajo con tarjeta casi llena, o pagar únicamente el "mínimo" durante 4 o más meses seguidos. |
| **4** | **Incremento de Línea (Expansión)** | *"Premio al cliente cumplido y responsable."* | Se aumenta el límite de crédito (por ejemplo, de \$20,000 a \$25,000 MXN). | Score excelente ($\ge 720$ pts), cero atrasos históricos, buen uso y más de 1 año de antigüedad. |
| **5 (Base)** | **Mantenimiento Regular** | *"Todo en orden, sin cambios."* | La tarjeta sigue operando exactamente con el mismo límite. | Clientes regulares que pagan bien pero aún no califican para un aumento de crédito. |

---

### 0.4 Glosario elemental de términos financieros para no especialistas
* **Score FICO / Comportamental:** Puntaje numérico (entre 300 y 850 puntos) que mide qué tan confiable y buen pagador es un cliente. Más de 720 es excelente (*Prime*); menos de 580 es riesgoso (*Subprime*).
* **Saldo Insoluto:** La cantidad exacta de dinero que el cliente ha gastado y actualmente le debe al banco en su tarjeta.
* **Límite de Crédito:** El monto máximo total que el banco le autoriza gastar a un cliente con su tarjeta.
* **Porcentaje de Uso de Línea:** Cuánto del límite total está ocupado. Si el límite es de \$10,000 y el saldo es de \$8,000, el uso es del 80%.
* **Días de Mora ($M_1, M_2, M_3$):** Días de retraso después de la fecha límite de pago. $M_1$ es el mes actual, $M_2$ el mes anterior y $M_3$ hace dos meses. Si $M_1 > M_2$, la deuda se está agravando (*roll-forward*).
* **Efecto Pago Mínimo ("Debt Treadmill"):** Cuando una persona solo abona el pago mínimo exigido en su estado de cuenta mes tras mes; la mayor parte se va a intereses y casi nada a la deuda, atrapando al cliente en una deuda interminable.
* **EWS (Early Warning System / Alertas Tempranas):** Semáforo preventivo que detecta síntomas sutiles de riesgo semanas antes de que el cliente deje de pagar.
* **XAI (Explainable AI / Explicabilidad Algorítmica):** La capacidad del sistema de no ser una "caja negra"; explica matemáticamente el porqué de cada decisión tomada.

---

### 0.5 ¿Dónde entra la Semana 5 en esta historia? (El "Derecho a la Explicación")
Imagine que usted va al banco y el cajero le dice: *"Su tarjeta ha sido recortada a la mitad y no sabemos por qué; el sistema así lo decidió"*. Esto genera enojo, desconfianza y viola las leyes financieras en México.

Durante esta **Semana 5**, se desarrolló e implementó el **Módulo de Explicabilidad Algorítmica (XAI)** y **Derecho a la Explicación**. Ahora, el sistema no solo decide qué hacer con la cuenta, sino que:
1. **Descompone la causa exacta en porcentajes:** Por ejemplo: *"51.5% debido a la caída de su score FICO y 48.5% por pagar solo el mínimo durante 5 meses"*.
2. **Muestra un Gráfico de Cascada interactivo (Waterfall Chart):** Ilustra visualmente cómo cada variable resta o suma solvencia al cliente.
3. **Le entrega al cliente una "Receta Médica" Financiera (Ruta de Rehabilitación):** En lugar de un rechazo tajante, el sistema calcula la meta exacta que debe cumplir el cliente para recuperar su crédito; por ejemplo: *"Si usted abona \$5,729.73 MXN para bajar su uso al 75% y realiza pagos completos los siguientes 2 meses, su tarjeta volverá a su límite original"*.

---

## 1. INTRODUCCIÓN Y CONTEXTO DE LA SEMANA 5 (FASE ENTERPRISE / 3ER PARCIAL)

El desarrollo del proyecto ha alcanzado el ciclo evaluativo del **Tercer Parcial**, habiendo superado con éxito las fases de cimentación arquitectónica, alertas tempranas preventivas (IFRS 9 Stage 2), reportería corporativa inmutable con firma digital criptográfica (PDF/Excel) y pruebas de estrés masivo a escala industrial (100,000 contratos a 59,384 ops/s).

En los entornos bancarios modernos de alta gama (*Enterprise Banking Platforms*), la toma de decisiones automatizada enfrenta un riguroso escrutinio normativo y ético. Tradicionalmente, la introducción de algoritmos avanzados de inteligencia artificial y árboles heurísticos complejos era criticada por operar bajo un paradigma de **"Caja Negra" (Black-Box)**, en el cual una cuenta resultaba cancelada, congelada o degradada sin que ni el oficial de crédito ni el acreditado comprendieran el peso individual de las variables causales.

Esta problemática está regulada formalmente en México y a nivel internacional:
* **Comisión Nacional Bancaria y de Valores (CNBV) — Circular Única de Bancos (CUB), Artículo 65:** Exige que cualquier modificación adversa a los límites o términos contractuales esté plenamente fundamentada en criterios objetivos, cuantificables y trazables para su eventual revisión ante comités de auditoría o la CONDUSEF.
* **Comité de Supervisión Bancaria de Basilea — Basilea III / Basilea IV (Pilar 2 - Revisión Supervisora):** Obliga a las entidades financieras a demostrar la transparencia de sus motores algorítmicos, exigiendo que las instituciones puedan justificar los factores de estrés subyacentes.
* **Reglamento General de Protección de Datos (GDPR, Artículo 22) / Normas de Transparencia Algorítmica:** Establece el **Derecho a la Explicación** (*Right to Explanation*), garantizando que ningún ciudadano quede sujeto a una decisión crediticia adversa automatizada sin conocer los motivos determinantes y sin contar con una vía para rectificar su situación.

En este marco, la **Semana 5** se dedicó a diseñar, codificar, validar y desplegar el **Módulo de Explicabilidad Algorítmica (XAI) y Atribución Local de Riesgo**, dotando al prototipo de transparencia algorítmica total (*White-Box System*) y generando planes prescriptivos de rehabilitación financiera individualizada.

---

## 2. MARCO METODOLÓGICO: EXPLICABILIDAD ALGORÍTMICA (XAI) Y ATRIBUCIÓN LOCAL DE RIESGO

### 2.1 Modelo Matemático de Estrés Multidimensional
Para evaluar con rigor científico el impacto de cada factor en una cuenta bancaria $i$, el motor descompone el estado comportamental del cliente en un vector de características:

$$\mathbf{x}_i = \big( S_i, U_i, M1_i, M2_i, M3_i, PM_i, OV_i, RE_i, L_i, B_i \big)$$

donde:
* $S_i \in [300, 850]$: Calificación crediticia FICO (*Score Comportamental*).
* $U_i \in [0, \infty)$: Porcentaje de utilización de la línea de crédito ($U_i = \frac{B_i}{L_i} \times 100$).
* $M1_i, M2_i, M3_i \in \mathbb{N}_0$: Días de atraso en el mes actual, previo y antepenúltimo.
* $PM_i \in \mathbb{N}_0$: Número de ciclos consecutivos cubriendo únicamente el pago mínimo.
* $OV_i \in \mathbb{N}_0$: Número de eventos de sobregiro operativo en los últimos 6 meses.
* $RE_i \in \{0, 1\}$: Bandera indicadora de reestructuración previa de pasivos.
* $L_i, B_i \in \mathbb{R}^+$: Límite de crédito actual y saldo insoluto deudor en moneda nacional (MXN).

A partir de este vector, se formula una función de estrés ponderado no lineal para cada una de las 5 dimensiones de riesgo:

#### 1. Factor de Estrés por Morosidad y Roll-Forward ($w_{\text{mora}}$)
Evalúa tanto el incumplimiento absoluto del mes corriente ($M1_i$) como la velocidad de deterioro intermensual (*Roll-Forward*):
$$w_{\text{mora}}(M1_i, M2_i) = \begin{cases} 
120.0 + 0.5 \times (M1_i - 90), & \text{si } M1_i \ge 90 \quad \text{(Default IFRS 9)} \\ 
75.0 + 1.5 \times \max(0, M1_i - M2_i), & \text{si } 30 \le M1_i < 90 \quad \text{(Contención)} \\ 
25.0 + 20.0 \times \left(\frac{M1_i}{30}\right), & \text{si } 0 < M1_i < 30 \quad \text{(Mora Incipiente)} \\ 
0.0, & \text{si } M1_i = 0 \quad \text{(Puntual)} 
\end{cases}$$

#### 2. Factor de Estrés por Saturación y Uso Crítico de Línea ($w_{\text{uso}}$)
Captura la probabilidad de insolvencia derivada del apalancamiento al límite de la capacidad:
$$w_{\text{uso}}(U_i) = \begin{cases} 
90.0 + 2.0 \times (U_i - 95.0), & \text{si } U_i \ge 95.0\% \quad \text{(Saturación Crítica)} \\ 
50.0 + 2.0 \times (U_i - 80.0), & \text{si } 80.0\% \le U_i < 95.0\% \quad \text{(Zona de Fatiga)} \\ 
1.5 \times (U_i - 75.0), & \text{si } 75.0\% < U_i < 80.0\% \\ 
0.0, & \text{si } U_i \le 75.0\% \quad \text{(Rango Saludable)} 
\end{cases}$$

#### 3. Factor de Déficit de Score Comportamental ($w_{\text{score}}$)
Mide la brecha de confiabilidad respecto a los umbrales institucionales de solvencia:
$$w_{\text{score}}(S_i) = \begin{cases} 
80.0 + 0.3 \times (580 - S_i), & \text{si } S_i < 580 \quad \text{(Calificación Subprime)} \\ 
45.0 + 0.2 \times (620 - S_i), & \text{si } 580 \le S_i < 620 \quad \text{(Vulnerabilidad Acentuada)} \\ 
0.1 \times (680 - S_i), & \text{si } 620 \le S_i < 680 \quad \text{(Zona Intermedia)} \\ 
0.0, & \text{si } S_i \ge 680 \quad \text{(Solvencia Aceptable)} 
\end{cases}$$

#### 4. Factor de Fatiga por Pagos Mínimos Consecutivos ($w_{\text{min}}$)
Modela el fenómeno del *Debt Treadmill* o revolvencia asfixiante:
$$w_{\text{min}}(PM_i) = \begin{cases} 
60.0 + 10.0 \times (PM_i - 4), & \text{si } PM_i \ge 4 \quad \text{(Alerta Crítica de Fatiga)} \\ 
12.0 \times PM_i, & \text{si } 2 \le PM_i < 4 \quad \text{(Revolvencia Incipiente)} \\ 
0.0, & \text{si } PM_i < 2 \quad \text{(Comportamiento Normal)} 
\end{cases}$$

#### 5. Factor de Riesgo Estructural y Sobregiros ($w_{\text{est}}$)
Penaliza fallas operativas de liquidez y antecedentes de quebranto:
$$w_{\text{est}}(OV_i, RE_i) = 25.0 \times OV_i + 70.0 \times RE_i$$

---

### 2.2 Normalización Local de Factores (Local Attribution Shares)
El estrés agregado de la cuenta es la suma de los componentes individuales:
$$W_{\text{total}} = w_{\text{mora}} + w_{\text{uso}} + w_{\text{score}} + w_{\text{min}} + w_{\text{est}}$$

Cuando $W_{\text{total}} > 0$, la contribución porcentual de cada dimensión de riesgo se normaliza de forma que su suma sea estrictamente igual a $100.0\%$:

$$\text{Share}_k = \frac{w_k}{W_{\text{total}}} \times 100\% \quad \text{donde} \quad \sum_{k=1}^5 \text{Share}_k = 100.0\%$$

A partir de esta distribución, el sistema aísla automáticamente:
1. **Factor Principal de Riesgo ($F_1$):** La variable con el mayor peso porcentual determinístico:
   $$F_1 = \arg\max_k \big(\text{Share}_k\big)$$
2. **Factor Secundario de Riesgo ($F_2$):** La variable que ocupa la segunda posición en magnitud de impacto.
3. **Porcentaje de Contribución Principal ($\text{Share}_{F_1}$):** Indicador de causalidad principal.

---

### 2.3 Mecánica del Gráfico de Cascada (Waterfall Attribution Chart)
Para traducir estos números abstractos a una representación gráfica interpretable de forma inmediata, se implementó la arquitectura de **Gráficos de Cascada (Waterfall Charts)**:
* **Punto de Partida (Base):** Se establece una *Capacidad Teórica de Solvencia* calibrada en $100.0$ puntos.
* **Deducciones Relativas:** Cada uno de los factores de estrés opera como una deducción negativa ponderada:
  $$\Delta_{\text{mora}} = -0.40 \cdot w_{\text{mora}}, \quad \Delta_{\text{uso}} = -0.35 \cdot w_{\text{uso}}, \quad \Delta_{\text{score}} = -0.25 \cdot w_{\text{score}}, \quad \Delta_{\text{min}} = -0.30 \cdot w_{\text{min}}, \quad \Delta_{\text{est}} = -0.30 \cdot w_{\text{est}}$$
* **Puntaje de Solvencia Neta (Total):** Es la barra resultante que consolida la salud residual de la cuenta, permitiendo visualizar visualmente si la cuenta cayó en zona de mitigación o contención.
* **Caso de Cuentas Prime (Expansión R4):** El gráfico invierte la polaridad, mostrando las bonificaciones acumuladas a partir del Score FICO base (650 puntos) por puntualidad intachable (+50 pts) y uso balanceado (+30 pts), justificando el otorgamiento del crédito ampliado.

---

### 2.4 Generación de la Ruta de Rehabilitación Crediticia Prescriptiva
Uno de los aportes más innovadores de este módulo consiste en no limitarse a un diagnóstico pasivo, sino calcular analíticamente la **acción financiera correctiva exacta** que requiere el cliente:

1. **Si el factor dominante es el Uso Excesivo de Línea ($U_i > 75\%$):**
   El motor calcula la masa monetaria en MXN necesaria para devolver el saldo al umbral de seguridad ($75\%$ del límite actual):
   $$\Delta \text{Pago}_{\text{saneamiento}} = \max\Big(0.0, \; B_i - \big(0.75 \times L_i\big)\Big)$$
   *Prescripción:* "Abonar al menos $\$\Delta \text{Pago}_{\text{saneamiento}}$ MXN para situar la utilización por debajo del 75%, habilitando el desbloqueo automático."

2. **Si el factor determinante es la Fatiga de Pagos Mínimos ($PM_i \ge 4$):**
   *Prescripción:* "Liquidar el saldo total para no generar intereses durante al menos 2 periodos de facturación continuos para romper el ciclo de financiamiento mínimo."

3. **Si el factor determinante es la Morosidad ($M1_i > 0$):**
   *Prescripción:* "Cubrir de inmediato el saldo vencido exigible para frenar el atraso de $M1_i$ días antes de que madure a mora severa de 60 o 90 días."

---

## 3. IMPLEMENTACIONES TÉCNICAS Y ARQUITECTURA DE SOFTWARE

### 3.1 Nuevo Módulo: `src/engine/explainability.py`
Se codificó desde cero un módulo especializado estructurado bajo patrones de diseño limpios, typing estricto y desacoplamiento de dependencias:

```python
class RiskExplainer:
    """
    Motor de Explicabilidad y Atribución Local de Riesgo de Crédito (XAI).
    Descompone las decisiones del motor comportamental en factores causales normalizados,
    genera dictámenes en lenguaje natural para el consumidor y provee rutas de rehabilitación prescriptivas.
    """
    def __init__(self, params: Optional[PolicyParameters] = None):
        self.params = params or PolicyParameters()

    def explain_decision(self, account: pd.Series) -> Dict[str, Any]:
        """Calcula la atribución de factores locales y expediente individual."""
        ...
        
    def explain_portfolio(self, df_decisions: pd.DataFrame) -> pd.DataFrame:
        """Enriquecimiento vectorial en lote para analítica masiva y reportería."""
        ...
```

El diccionario resultante de `explain_decision` entrega una estructura completa:
* `id_cliente` e `id_contrato`.
* `regla_disparada`, `decision_final` y `codigo_razon`.
* `factor_principal`, `factor_secundario` y `pct_principal`.
* `attribution_shares`: Diccionario con el desglose porcentual que suma exactamente 100%.
* `waterfall_data`: Estructura serializable con etiquetas, valores y tipos de barra (`relative` vs. `total`) lista para Plotly.
* `explicacion_consumidor`: Texto redactado en lenguaje natural ciudadano y respetuoso.
* `ruta_rehabilitacion`: Instrucción operativa cuantitativa para sanear la cuenta.
* `base_regulatoria`: Fundamentación legal (CNBV CUB Art. 65 / Basilea III Pilar 2 / LTOSF).

### 3.2 Exportación Centralizada en `src/engine/__init__.py`
Se actualizaron los puntos de entrada del paquete exponiendo `RiskExplainer`, `explain_decision` y `explain_portfolio`, garantizando compatibilidad con toda la suite de pruebas y la capa de presentación.

### 3.3 Integración en la Interfaz Gráfica (`src/app/dashboard.py`)
Se modificó el dashboard interactivo para dar visibilidad plena a las nuevas capacidades:
1. **Pestaña 4 ("🔍 Expediente y Auditoría 360°"):**
   * Se incorporó el widget interactivo de **Atribución Local de Riesgo** con el gráfico Plotly Waterfall dinámico.
   * Se añadió la tarjeta corporativa de **Derecho a la Explicación** que presenta la explicación transparente al consumidor, los factores clave primario/secundario con sus porcentajes y la caja resaltada de la **Ruta de Rehabilitación Prescriptiva**.
   * Se incluyó el distintivo con la cita al marco legal de la CNBV y Basilea III.
2. **Pestaña 5 ("📁 Cartera Decidida & Logs"):**
   * Se añadieron las columnas `FACTOR_PRINCIPAL_RIESGO`, `PCT_CONTRIBUCION_PRINCIPAL` y `ACCION_REHABILITACION_RECOMENDADA` a la tabla interactiva de auditoría.
   * Se añadió una sección analítica desplegable con una gráfica de barras horizontal que cuantifica la distribución de los factores causales principales a través de toda la cartera de crédito.
3. **Barra Lateral (Sidebar):**
   * Se actualizó la bitácora visible (*Changelog*) documentando la versión **v3.5.0**.

---

## 4. RESULTADOS EXPERIMENTALES SOBRE LA CARTERA BASE (2,500 CUENTAS)

Para validar el rigor numérico del módulo, se ejecutó una corrida completa sobre la cartera sintética calibrada de **2,500 clientes**.

### 4.1 Distribución Global de Decisiones del Motor
De las 2,500 cuentas procesadas de manera determinística, la distribución de decisiones se comportó de la siguiente forma:

| Decisión Estratégica Asignada | Regla Gatillo | Volumen de Cuentas | Participación (%) |
| :--- | :---: | :---: | :---: |
| **MANTENER_CONDICIONES_ACTUALES** | $R_0$ | 1,132 | 45.28% |
| **INCREMENTAR_LINEA_PROACTIVO** | $R_4$ | 625 | 25.00% |
| **REDUCIR_LINEA_PREVENTIVA** | $R_3$ | 399 | 15.96% |
| **BLOQUEO_TEMPORAL_LINEA** | $R_2$ | 219 | 8.76% |
| **CANCELAR_LINEA_Y_ENVIO_COBRANZA** | $R_1$ | 125 | 5.00% |
| **TOTAL CARTERA ANALIZADA** | — | **2,500** | **100.00%** |

---

### 4.2 Desglose Cuantitativo de Causas Raíz (Factores Principales XAI)
La ejecución del motor `RiskExplainer` sobre las 2,500 cuentas arrojó la siguiente descomposición de factores causales predominantes:

| Factor Causal Principal de Riesgo / Mérito | Total Cuentas | Participación (%) | Interpretación Financiera |
| :--- | :---: | :---: | :--- |
| **Morosidad y Roll-Forward** | 639 | 25.56% | Atrasos activos ($M1$) o aceleración de mora entre periodos ($M1 > M2$). |
| **Déficit de Score Comportamental** | 519 | 20.76% | Calificaciones FICO por debajo de 580 o 620 puntos. |
| **Score Comportamental Prime** | 453 | 18.12% | Historial impecable con score $\ge 720$ pts (Mérito de Expansión). |
| **Fatiga de Pagos Mínimos Consecutivos** | 273 | 10.92% | Revolvencia persistente con 4 o más ciclos consecutivos de pago mínimo. |
| **Sobregiros o Reestructura Previa** | 249 | 9.96% | Excesos operativos de saldo sobre el límite o convenios previos. |
| **Historial de Cero Morosidad (M1-M3)** | 172 | 6.88% | Cumplimiento perfecto en el trimestre (Mérito complementario de Expansión). |
| **Perfil dentro de Tolerancia Estándar** | 120 | 4.80% | Cuentas regulares sin estrés crediticio ni méritos extraordinarios. |
| **Saturación de Línea de Crédito** | 75 | 3.00% | Utilización severa ($\ge 95\%$) como causa dominante aislada. |
| **TOTAL CUENTAS AUDITADAS** | **2,500** | **100.00%** | **Consistencia y Cobertura Total (0 Cuentas Huérfanas)** |

---

### 4.3 Casos de Estudio Reales Extraídos del Motor

#### Caso 1: Mitigación Preventiva por Déficit de Score y Utilización Crítica
* **Identificador de Cliente:** `CLI-10002073`
* **Score FICO:** 529 puntos (Rango Subprime)
* **Utilización:** 87.92% de la línea de crédito
* **Pagos Mínimos:** 2 pagos consecutivos
* **Regla Disparada:** `R3_MITIGACION` $\rightarrow$ `REDUCIR_LINEA_PREVENTIVA`
* **Factor Principal XAI:** **Déficit de Score Comportamental** (Contribución: **51.5%**)
* **Factor Secundario XAI:** **Saturación de Línea de Crédito** (Contribución: **38.2%**)
* **Dictamen Transparente (Derecho a la Explicación):**
  > *"Su límite de crédito fue ajustado preventivamente de \$12,000.00 a \$7,200.00 MXN. Esta medida responde a indicios de sobreendeudamiento: utilización elevada (87.9%), 2 ciclos consecutivos cubriendo únicamente el pago mínimo o disminución del score a 529 pts."*
* **Ruta de Rehabilitación Prescriptiva Calculada:**
  > *"Amortizar al menos \$5,729.73 MXN del saldo insoluto y liquidar el saldo total durante los próximos 2 ciclos de facturación consecutivos para restituir su capacidad de endeudamiento."*

#### Caso 2: Contención Inmediata por Mora Roll-Forward
* **Identificador de Cliente:** `CLI-10002288`
* **Mora Actual ($M1$):** 41 días
* **Mora Mes Anterior ($M2$):** 8 días (Aceleración de $+33$ días de atraso)
* **Utilización:** 66.0%
* **Regla Disparada:** `R2_CONTENCION` $\rightarrow$ `BLOQUEO_TEMPORAL_LINEA`
* **Factor Principal XAI:** **Morosidad y Roll-Forward** (Contribución: **36.6%**)
* **Ruta de Rehabilitación Prescriptiva Calculada:**
  > *"Abonar de inmediato el pago mínimo vencido y realizar un aporte de al menos \$0.00 MXN para reducir la utilización al 75% o menos, lo cual habilitará la reactivación automática de su plástico."*

#### Caso 3: Expansión Proactiva por Perfil Prime
* **Identificador de Cliente:** `CLI-10000498`
* **Score FICO:** 824 puntos (Super-Prime)
* **Utilización:** 55.86% (Rango saludable entre 40% y 75%)
* **Atrasos históricos:** 0 días en $M1, M2$ y $M3$
* **Regla Disparada:** `R4_EXPANSION` $\rightarrow$ `INCREMENTAR_LINEA_PROACTIVO`
* **Factor Principal XAI:** **Score Comportamental Prime** (Contribución: **50.8%**)
* **Factor Secundario XAI:** **Historial de Cero Morosidad (M1-M3)** (Contribución: **27.6%**)
* **Ruta de Conservación Prescriptiva:**
  > *"Para conservar este beneficio y acceder a futuros incrementos, continúe manteniendo su utilización entre el 40% y el 75%, y liquidando al menos el pago para no generar intereses en cada corte."*

---

## 5. VALIDACIÓN MEDIANTE PRUEBAS UNITARIAS AUTOMATIZADAS (PYTEST)

Se agregaron tres pruebas unitarias automatizadas en `tests/test_rules_engine.py`, elevando la cobertura a **22 pruebas unitarias totales**:

```powershell
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\marco\OneDrive\Documents\Proyecto Residencias
collected 22 items

tests/test_rules_engine.py::test_rule_1_knockout_mora_90 PASSED          [  4%]
tests/test_rules_engine.py::test_rule_1_knockout_reestructura_mora_30 PASSED [  9%]
tests/test_rules_engine.py::test_rule_2_contencion_roll_forward PASSED   [ 13%]
tests/test_rules_engine.py::test_rule_2_contencion_uso_critico_mora PASSED [ 18%]
tests/test_rules_engine.py::test_rule_3_mitigacion_score_bajo_alto_uso PASSED [ 22%]
tests/test_rules_engine.py::test_rule_3_mitigacion_minimos_consecutivos PASSED [ 27%]
tests/test_rules_engine.py::test_rule_4_expansion_prime PASSED           [ 31%]
tests/test_rules_engine.py::test_rule_0_mantenimiento_regular PASSED     [ 36%]
tests/test_rules_engine.py::test_precedence_hierarchy_protection PASSED  [ 40%]
tests/test_rules_engine.py::test_audit_summary_generation PASSED         [ 45%]
tests/test_rules_engine.py::test_dynamic_matrix_sizing PASSED            [ 50%]
tests/test_rules_engine.py::test_champion_challenger_simulation PASSED   [ 54%]
tests/test_rules_engine.py::test_ews_individual_indicators PASSED        [ 59%]
tests/test_rules_engine.py::test_ews_risk_tiers_classification PASSED    [ 63%]
tests/test_rules_engine.py::test_ews_summary_generation PASSED           [ 68%]
tests/test_rules_engine.py::test_pdf_report_generation PASSED            [ 72%]
tests/test_rules_engine.py::test_excel_workbook_generation PASSED        [ 77%]
tests/test_rules_engine.py::test_stress_testing_scalability_benchmark PASSED [ 81%]
tests/test_rules_engine.py::test_macroeconomic_stress_scenarios PASSED   [ 86%]
tests/test_rules_engine.py::test_explainability_individual_adverse_account PASSED [ 90%]
tests/test_rules_engine.py::test_explainability_individual_prime_account PASSED [ 95%]
tests/test_rules_engine.py::test_explainability_portfolio_batch PASSED   [100%]

============================= 22 passed in 1.98s ==============================
```

### Detalle de las nuevas pruebas de la Semana 5:
1. `test_explainability_individual_adverse_account`: Verifica que en una cuenta en riesgo (mitigación R3) la suma de participaciones de factores sea estrictamente igual a $100.0\% \pm 0.5\%$, que el factor causal principal sea coherente con los signos vitales del cliente y que la ruta de rehabilitación incluya montos monetarios en MXN.
2. `test_explainability_individual_prime_account`: Comprueba la asignación de mérito crediticio positivo en cuentas de expansión R4, verificando la construcción de los escalones Waterfall de Score Prime y la ausencia de penalizaciones punitivas.
3. `test_explainability_portfolio_batch`: Ejecuta el motor explicativo sobre un lote masivo de cuentas y asegura que ninguna columna resultante contenga valores nulos (`NaN`), certificando la robustez en producción.

---

## 6. BITÁCORA ACUMULADA DE CONTROL DE CAMBIOS (CHANGELOG SEMANAS 1 A 5)

| Versión | Periodo | Hito Metodológico / Módulos Agregados | Racional Técnico y de Negocio |
| :---: | :--- | :--- | :--- |
| **v1.0.0** | Línea Base | * **Arquitectura Limpia:** Contratos Pydantic, pipeline comportamental y árbol de prelación jerárquica ($R_1 \dots R_4, R_0$).<br>* **Auditoría Básica:** Códigos de razón determinísticos. | Erradicar la dependencia de hojas de cálculo de Excel manuales, propensas a errores humanos y sin auditoría. |
| **v1.5.0** | Semana 1 | * **Champion / Challenger:** Módulo de A/B Testing estocástico.<br>* **Matriz Bidimensional:** Incrementos y recortes por decil FICO.<br>* **Velocímetro FICO:** UI con gauge interactivo. | Evitar salidas masivas a ciegas que provoquen sobreexposición crediticia o cancelaciones injustificadas. |
| **v2.0.0** | Semana 2 | * **Alertas Tempranas (EWS):** 4 indicadores prospectivos.<br>* **Semáforos IFRS 9 Stage 2:** Clasificación Verde, Amarillo, Naranja y Rojo.<br>* **Matriz de Anticipación:** Cruce de alertas vs. decisión reactiva. | Interceptar síntomas de asfixia financiera con 30 a 60 días de antelación antes de que el cliente caiga en mora severa. |
| **v2.5.0** | Semana 3 | * **Reporting PDF Formal:** ReportLab con `NumberedCanvas`, tabla de balance y firma digital SHA-256.<br>* **Cuaderno Excel (.xlsx):** OpenPyXL con 4 hojas corporativas y formato condicional. | Satisfacer la obligación regulatoria de emitir expedientes con valor probatorio inmutable para entes supervisores. |
| **v3.0.0** | Semana 4 | * **Pruebas de Estrés Masivo:** Benchmark hasta 100,000 cuentas en 1.68 s (59,384 ops/s, 16.8 µs latencia).<br>* **Sensibilidad Macroeconómica:** Simulación de choques de recesión y crisis sistémica severa. | Demostrar escalabilidad lineal $\mathcal{O}(N)$ y capacidad algorítmica de contracción defensiva ante crisis financieras. |
| **v3.5.0** | **Semana 5 (Actual)** | * **Explicabilidad Algorítmica (XAI):** Módulo `explainability.py` con atribución local normalizada a 100%.<br>* **Waterfall Charts en Plotly:** Desglose visual de penalizaciones y méritos.<br>* **Derecho a la Explicación:** Dictámenes transparentes para el cliente (CNBV Art. 65 / Basilea III).<br>* **Ruta de Rehabilitación Prescriptiva:** Metas exactas de saneamiento en MXN. | Erradicar modelos de "Caja Negra" (Black-Box), cumplir con la normativa bancaria nacional e internacional y empoderar al acreditado. |

---

## 7. CRONOGRAMA DE TRABAJO RESTANTE (SEMANAS 6, 7 Y 8 — CIERRE DEL 3ER PARCIAL)

Para continuar enriqueciendo el sistema y completar el ciclo de evaluación del Tercer Parcial con un estándar de ingeniería de software sobresaliente, se proyectan las siguientes actividades para las semanas restantes:

```
                          CRONOGRAMA DE CIERRE DEL 3ER PARCIAL
                          
  [Semana 5]  Explicabilidad Algorítmica (XAI) y Derecho a la Explicación CNBV    (COMPLETADO)
       │
  [Semana 6]  Optimización Financiera RAROC y Pérdida Esperada (IFRS 9 PD/LGD)     (EN PROCESO)
       │
  [Semana 7]  Módulo de Reglas Sintomáticas Anti-Fraude Transaccional              (PLANIFICADO)
       │
  [Semana 8]  Empaquetado Docker Enterprise, Consolidación y Defensa Final        (PLANIFICADO)
```

1. **Semana 6: Módulo de Optimización de Límites mediante Rentabilidad Ajustada por Riesgo (RAROC) y Pérdida Esperada (Expected Loss):**
   * Modelado econométrico de la Pérdida Esperada bajo IFRS 9:
     $$\text{Pérdida Esperada (PE)} = \text{Probabilidad de Incumplimiento (PD)} \times \text{Severidad de la Pérdida (LGD)} \times \text{Exposición al Momento del Incumplimiento (EAD)}$$
   * Dimensionamiento optimizado de líneas de crédito que maximice el rendimiento sobre capital regulatorio (*Risk-Adjusted Return on Capital*).
2. **Semana 7: Módulo de Reglas Sintomáticas Anti-Fraude Transaccional:**
   * Inclusión de validaciones comportamentales de seguridad: saltos atípicos de ticket promedio, cambios drásticos de velocidad transaccional y patrones de clonación de plásticos.
   * Regla de congelamiento preventivo por bandera de sospecha de fraude operativo.
3. **Semana 8: Consolidación Enterprise, Empaquetado en Contenedores (Docker) y Preparación de la Memoria Final:**
   * Creación del archivo `Dockerfile` y `docker-compose.yml` multi-etapa optimizado para despliegues bancarios locales en nube privada (*On-Premises / Private Cloud*).
   * Redacción consolidada de la Memoria Técnica Definitiva de Residencia Profesional para la División de Informática del TESE.

---

## 8. FIRMAS DE CONFORMIDAD Y AVAL INSTITUCIONAL

Se entrega el presente informe metodológico en cumplimiento con los lineamientos académicos de la Residencia Profesional de la División de Informática del Tecnológico de Estudios Superiores de Ecatepec, avalando que el código fuente, la batería de pruebas y la plataforma en la nube reflejan fielmente las especificaciones descritas.

<br><br>

```
_____________________________________________          _____________________________________________
        Marco Antonio Oroza Ortega                                Asesor Académico / Revisor
                 Residente                                         División de Informática
    Tecnológico de Estudios Superiores de Ecatepec          Tecnológico de Estudios Superiores de Ecatepec
```

