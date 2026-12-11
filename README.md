# Kiva | Auditoría de calidad de préstamos de microfinanzas

**Pregunta:** ¿permite un extracto de préstamos estimar qué proporción alcanza el objetivo de financiación?

**Respuesta:** no con este extracto. Los 42.308 registros tienen un importe financiado igual al solicitado. Esto permite revisar coherencia y describir los registros observados, pero no estimar la tasa de éxito de la plataforma, comparar préstamos financiados y no financiados ni entrenar un modelo con esa variable objetivo: no hay ejemplos de contraste.

## Datos y verificación

Proyecto de portafolio independiente, a partir de un extracto usado durante la formación. La familia de datos se documenta en [Data Science for Good: Kiva Crowdfunding](https://www.kaggle.com/datasets/kiva/data-science-for-good-kiva-crowdfunding). No hay afiliación con Kiva. El archivo local es un subconjunto cuya selección y representatividad no se han verificado; no se incluye aquí.

| Control | Resultado del extracto |
| --- | ---: |
| Filas contadas por el parser CSV | 42.308 |
| ID no vacíos distintos | 42.308 |
| Códigos de país distintos con formato de dos letras | 74 |
| Filas con importe financiado igual al solicitado | 42.308 |
| Filas con financiación registrada antes de la publicación | 0 de 42.308 comparables |
| Valores ausentes en los seis campos auditados | 0 |

El nombre del archivo incluye «42304», pero el conteo lógico dio 42.308. No se usó el nombre como prueba de cobertura. Los controles de formato no certifican que los códigos sean oficiales; la ausencia de faltantes se refiere solo a las seis columnas auditadas. No se imputaron, eliminaron ni reescribieron registros. Se compararon importes dentro de la misma fila, sin sumar monedas distintas.

**Decisión práctica:** si la pregunta es qué préstamos tienen más probabilidad de financiarse, hay que obtener un extracto que incluya préstamos no financiados o parcialmente financiados, documentar cómo se seleccionaron y fijar una fecha de observación antes de modelar.

## Reproducir la auditoría

Requiere Python 3.9 o posterior. No hay dependencias externas.

```bash
python audit_kiva.py muestra_sintetica.csv
python -m unittest -v
```

Para otro extracto, ejecuta `python audit_kiva.py "ruta/al/archivo.csv"`. Columnas requeridas: `id`, `loan_amount`, `funded_amount`, `country_code`, `posted_time`, `funded_time`. Las fechas comparadas deben tener zona horaria. El script lee el CSV original y solo imprime recuentos en JSON. [Resultado agregado del extracto auditado](resultado_real.json). No incluye IDs, nombres ni filas del extracto.

La muestra sintética contiene anomalías intencionadas: ID repetido, importe negativo, financiación superior al importe solicitado y fecha incoherente. Las pruebas verifican que el auditor los detecta y que rechaza una cabecera incompleta.
