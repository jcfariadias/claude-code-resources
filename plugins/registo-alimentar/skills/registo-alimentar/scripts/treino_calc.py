#!/usr/bin/env python3
"""Calcula as kcal líquidas de treino a registar (ver references/treinos.md).

Uso:
  treino_calc.py --tipo corrida --min 48 --km 9.32 --relogio 815 --peso 80
  treino_calc.py --tipo hiit    --min 46 --relogio 394
  treino_calc.py --tipo natacao --min 26 --peso 80 [--min-nado 22] [--met 6] [--relogio 375]
  treino_calc.py --tipo natacao --leve

Repouso: --basal KCAL/DIA (metabolismo basal do Perfil) ou --repouso KCAL/MIN (omissão 1,4).
tipos: corrida | hiit (HIIT, CrossFit, Hyrox, AMRAP, força) | natacao
"""
import argparse

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--tipo", required=True, choices=["corrida", "hiit", "natacao"])
p.add_argument("--min", type=float, default=0, help="duração total (min)")
p.add_argument("--km", type=float, default=0)
p.add_argument("--relogio", type=float, default=0, help="kcal totais do relógio")
p.add_argument("--peso", type=float, help="peso em kg (Perfil)")
p.add_argument("--basal", type=float, help="metabolismo basal (kcal/dia) para estimar o repouso")
p.add_argument("--repouso", type=float, help="gasto em repouso (kcal/min); omissão 1,4")
p.add_argument("--fator", type=float, default=0.75, help="fração do líquido em HIIT/força (omissão 0,75)")
p.add_argument("--met", type=float, default=6.0, help="MET da natação (omissão 6, crawl moderado)")
p.add_argument("--min-nado", type=float, help="minutos efetivos a nadar (omissão = --min)")
p.add_argument("--leve", action="store_true", help="natação de recuperação muito leve")
a = p.parse_args()

rep_min = a.repouso or (a.basal / 1440 if a.basal else 1.4)
repouso = a.min * rep_min
liq_rel = max(a.relogio - repouso, 0)

if a.tipo == "corrida":
    teorico = a.peso * a.km - 2 * a.min if a.peso and a.km else None
    print(f"líquido relógio: {liq_rel:.0f}" if a.relogio else "sem kcal do relógio")
    if teorico is not None:
        print(f"teórico (1 kcal/kg/km − 2 kcal/min): {teorico:.0f}")
    reg = liq_rel or teorico
    print(f"registar: {reg:.0f}" if reg else "faltam dados: --relogio ou --peso e --km")
elif a.tipo == "hiit":
    if not a.relogio:
        p.error("hiit precisa de --relogio")
    print(f"líquido relógio: {liq_rel:.0f} | registar ({a.fator:.0%}): {liq_rel * a.fator:.0f}")
else:
    if a.leve or not (a.peso and a.min):
        print("registar: ~60–160 kcal (natação leve; usar o extremo baixo para FC 80–110)"
              + ("" if a.leve else " — para estimar por MET indicar --peso e --min"))
    else:
        nado = a.min_nado or a.min
        bruto = a.met * a.peso * nado / 60
        est = bruto - repouso
        print(f"MET {a.met:g} × {a.peso:g} kg × {nado:g} min = {bruto:.0f} bruto; − repouso {repouso:.0f}")
        if a.relogio:
            print(f"relógio {a.relogio:.0f} (costuma sobrestimar ~40%)")
        print(f"registar: {est:.0f}")
