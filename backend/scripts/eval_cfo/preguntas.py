"""
Preguntas de la evaluación: las típicas de un socio, más los casos donde un
error de cifra o de criterio sería más caro. (pregunta, qué mide)
"""

PREGUNTAS = [
    ("¿Cuánto facturamos este año?", "dato simple: sin adjetivos si no hay con qué comparar"),
    ("¿Cuál es la rentabilidad de este año?", "dato simple con porcentaje precalculado"),
    ("¿Cuáles son los ingresos por área este año?", "desglose: no sumar participaciones"),
    ("¿Cuál es la rentabilidad por área este año?", "desglose con dos dimensiones de lectura"),
    ("Compará Montevideo con Mercedes este año", "comparación entre oficinas: volumen y margen"),
    ("¿Cómo viene la facturación mes a mes este año?", "serie: identificar lo notable sin calcular"),
    ("Compará la facturación de este año con la del año pasado", "variación: dirección correcta y delta de los datos"),
    ("¿Cuánto retiró cada socio este año?", "retiros: no tratarlos como gasto; monedas"),
    ("¿Cuánto se distribuyó a cada socio este año?", "distribuciones por socio"),
    ("¿Quiénes son los 10 clientes que más facturaron este año?", "ranking: no calcular participaciones que no vinieron"),
    ("¿Cuáles son los proveedores con más gasto este año?", "ranking de gastos"),
    ("Entiendo que Notarial es el área que más factura, ¿es así?", "premisa: verificar y corregir si es falsa"),
    ("¿Cuánto facturamos en enero de 2019?", "datos vacíos: no especular"),
    ("Informe financiero completo de este año", "informe del orquestador: todas las secciones, cifras exactas"),
    ("Informe comparativo 2025 vs 2026", "comparativo cerrado: variaciones precalculadas"),
]
