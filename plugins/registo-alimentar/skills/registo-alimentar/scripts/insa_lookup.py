#!/usr/bin/env python3
"""Pesquisa na tabela INSA (insa_tca.xlsx) e devolve valores por 100 g.

Uso:
  python3 insa_lookup.py "frango grelhado" [mais termos...]   # todos os termos têm de aparecer no nome
  python3 insa_lookup.py --code 250                            # por código INSA
  python3 insa_lookup.py "banana" --grams 115                  # escala para uma porção
"""
import argparse, os, sys, unicodedata
try:
    import openpyxl
except ImportError:
    sys.exit("Falta o openpyxl (pip install openpyxl).")

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "references", "insa_tca.xlsx")
COLS = {"kcal": 5, "gordura": 7, "hidratos": 13, "fibra": 18, "proteina": 19}

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.lower()

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0

def main():
    p = argparse.ArgumentParser()
    p.add_argument("terms", nargs="*")
    p.add_argument("--code")
    p.add_argument("--grams", type=float, default=100.0)
    p.add_argument("--limit", type=int, default=25)
    a = p.parse_args()
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))[2:]
    terms = [norm(t) for t in a.terms]
    hits = []
    for r in rows:
        if r[0] is None:
            continue
        if a.code and str(r[0]) != str(a.code):
            continue
        if terms and not all(t in norm(r[1]) for t in terms):
            continue
        hits.append(r)
    if not hits:
        print("Sem resultados. Tenta outro termo (ex.: singular, sem acentos, 'cozido', 'cru').")
        return
    f = a.grams / 100.0
    print(f"Valores para {a.grams:g} g | Fonte: INSA v7.1 (2026)")
    print("cod | alimento | kcal | prot | hidratos | gordura | fibra")
    for r in hits[: a.limit]:
        v = {k: num(r[i]) * f for k, i in COLS.items()}
        print(f"{r[0]} | {r[1]} | {v['kcal']:.0f} | {v['proteina']:.1f} | {v['hidratos']:.1f} | {v['gordura']:.1f} | {v['fibra']:.1f}")
    if len(hits) > a.limit:
        print(f"... mais {len(hits) - a.limit} resultados; refina a pesquisa.")

if __name__ == "__main__":
    main()
