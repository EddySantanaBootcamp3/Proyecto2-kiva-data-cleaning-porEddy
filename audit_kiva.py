"""Audita un extracto CSV de Kiva sin mostrar registros individuales."""
import argparse
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

FIELDS = ("id", "loan_amount", "funded_amount", "country_code", "posted_time", "funded_time")

def value(raw):
    return (raw or "").strip()

def amount(raw):
    try:
        n = Decimal(raw)
        return n if n.is_finite() else None
    except InvalidOperation:
        return None

def timestamp(raw):
    try:
        result = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return result if result.utcoffset() is not None else None
    except ValueError:
        return None

def audit(path):
    counts, missing = Counter(), Counter()
    ids, countries = set(), set()
    with Path(path).open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        absent = set(FIELDS) - set(reader.fieldnames or ())
        if absent:
            raise ValueError("Columnas requeridas ausentes: " + ", ".join(sorted(absent)))
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Cabecera no válida con columnas repetidas")
        for record in reader:
            counts["filas"] += 1
            if None in record or any(v is None for v in record.values()):
                counts["filas_irregulares"] += 1
            v = {field: value(record.get(field)) for field in FIELDS}
            missing.update(field for field in FIELDS if not v[field])
            ident = v["id"]
            if ident:
                if ident in ids:
                    counts["id_repetido"] += 1
                ids.add(ident)
            code = v["country_code"].upper()
            if code:
                if len(code) == 2 and code.isascii() and code.isalpha():
                    countries.add(code)
                else:
                    counts["codigos_pais_formato_invalido"] += 1
            requested = amount(v["loan_amount"])
            funded = amount(v["funded_amount"])
            for name, result in (("loan_amount", requested), ("funded_amount", funded)):
                if v[name] and (result is None or result < 0):
                    counts[name + "_invalido"] += 1
            if requested is not None and funded is not None and requested >= 0 and funded >= 0:
                counts["filas_importes_validos"] += 1
                counts["financiado_supera_solicitado"] += funded > requested
                counts["solicitado_cero"] += requested == 0
                counts["financiado_igual_solicitado"] += funded == requested
                counts["financiado_inferior_solicitado"] += funded < requested
            posted = timestamp(v["posted_time"])
            closed = timestamp(v["funded_time"])
            for name, result in (("posted_time", posted), ("funded_time", closed)):
                if v[name] and result is None:
                    counts[name + "_invalido"] += 1
            if posted is not None and closed is not None:
                counts["filas_fechas_comparables"] += 1
                counts["financiacion_anterior_publicacion"] += closed < posted
    keys = ("filas", "filas_irregulares", "id_repetido", "codigos_pais_formato_invalido",
            "loan_amount_invalido", "funded_amount_invalido", "filas_importes_validos",
            "financiado_supera_solicitado", "financiado_igual_solicitado", "financiado_inferior_solicitado", "solicitado_cero", "posted_time_invalido",
            "funded_time_invalido", "filas_fechas_comparables", "financiacion_anterior_publicacion")
    return {**{k: counts[k] for k in keys}, "ids_distintos_no_vacios": len(ids),
            "codigos_pais_distintos": len(countries), "ausentes": {k: missing[k] for k in FIELDS}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Extracto CSV local; no se modifica")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.csv), ensure_ascii=False, indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"No se pudo auditar el CSV: {exc}\n")

if __name__ == "__main__":
    main()
