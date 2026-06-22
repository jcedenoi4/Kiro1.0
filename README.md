# crispdm-Cedeño-P1

## Información del Autor

| Campo | Detalle |
|---|---|
| **Autor** | Jilmar Cedeño |
| **Correo** | jcedenoi4@uteq.edu.ec |
| **Fecha** | Junio 2026 |
| **Repositorio** | crispdm-Cedeño-P1 |

---

## Problema de Negocio

Las instituciones financieras enfrentan pérdidas millonarias por fraude transaccional. Los sistemas tradicionales basados en reglas generan altas tasas de falsos positivos, afectan la experiencia del cliente y no escalan ante patrones nuevos de fraude. Se requiere una plataforma de detección de fraude basada en machine learning que opere en tiempo real, sea explicable y cumpla con normativa regulatoria.

---

## Objetivos de la Práctica

1. Aplicar la metodología CRISP-DM completa para definir un proyecto de ML de detección de fraude transaccional.
2. Identificar y gestionar stakeholders con la matriz de Mendelow.
3. Redactar un Project Charter con OKRs verificables.
4. Especificar requisitos funcionales y no funcionales con trazabilidad ISO/IEC 29148.
5. Diseñar la arquitectura preliminar usando el modelo C4 en Structurizr DSL.
6. Modelar amenazas de seguridad con la metodología STRIDE usando pytm.

---

## Estructura del Repositorio

```
├── docs/               # Entregables en Markdown y Excel
│   ├── project_charter.md
│   ├── okrs.md
│   ├── requirements.md
│   ├── architecture.md
│   ├── stakeholders.png
│   └── trazabilidad.xlsx
├── diagrams/           # Diagramas C4 en Structurizr DSL
│   ├── context.dsl
│   └── container.dsl
├── src/                # Scripts Python
│   └── stakeholders_matrix.py
├── threat_model/       # Modelo STRIDE con pytm
│   ├── tm.py
│   └── threats.md
├── app/                # Aplicación VinoTech (backend + frontend)
├── requirements.txt
└── README.md
```

---

## Dependencias Mínimas

Ver `requirements.txt` para la lista completa de dependencias del proyecto.

---

## Cómo Ejecutar

```bash
# Crear entorno virtual
python -m venv .venv

# Activar (Windows)
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Generar matriz de stakeholders
python src/stakeholders_matrix.py

# Generar matriz de trazabilidad
python src/trazabilidad.py

# Ejecutar threat model
python threat_model/tm.py
```
