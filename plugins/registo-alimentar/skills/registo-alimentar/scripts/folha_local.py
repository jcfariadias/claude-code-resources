#!/usr/bin/env python3
"""Folha de registo alimentar num ficheiro .xlsx local (Excel, LibreOffice, Numbers,
ou um ficheiro sincronizado por OneDrive/Google Drive/Dropbox).

Também gera o modelo usado por todos os backends (Google Sheets, Excel 365, local).

Uso:
  folha_local.py criar FICHEIRO [--inicio AAAA-MM-DD] [--forcar]
  folha_local.py ler FICHEIRO SEPARADOR [--ultimas N]
  folha_local.py adicionar FICHEIRO SEPARADOR --json '[["2026-12-01","Almoço","Arroz",...], ...]'
  folha_local.py atualizar FICHEIRO SEPARADOR LINHA --json '[...]' [--coluna A]
  folha_local.py apagar FICHEIRO SEPARADOR LINHA
  folha_local.py perfil FICHEIRO [--definir "Peso (kg)=80" ...]
  folha_local.py resumo FICHEIRO [--data AAAA-MM-DD] [--dias N] [--semana AAAA-MM-DD]

Separadores: Resumo, Registo, Treinos, Perfil, Produtos, Preferencias.
Datas: escrever em ISO (AAAA-MM-DD); ficam como datas reais na folha.
Fechar o ficheiro no Excel/LibreOffice antes de escrever.
"""
import argparse, datetime as dt, json, os, sys, unicodedata

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter, column_index_from_string
except ImportError:
    sys.exit("Falta o openpyxl (pip install openpyxl).")

REFEICOES = ["Pequeno-almoço", "Almoço", "Lanche", "Jantar", "Sobremesa", "Ceia", "Snack"]
EPOCH = dt.date(1899, 12, 30)  # série de datas comum a Excel e Google Sheets
RESUMO_DIAS = 366
INSA = ("Fonte: Base de Dados da Composição de Alimentos. Instituto Nacional de Saúde "
        "Doutor Ricardo Jorge, I. P.- INSA. v 7.1 - 2026.")

HEAD = {
    "Registo": ["Data", "Refeição", "Alimento", "Quantidade", "Calorias (kcal)", "Proteína (g)",
                "Hidratos (g)", "Gordura (g)", "Fibra (g)", "Notas"],
    "Treinos": ["Data", "Tipo", "Descrição", "Duração (min)", "Distância (km)", "FC média",
                "Kcal relógio", "Kcal líquidas (estimativa)", "Notas"],
    "Produtos": ["Produto", "Porção base", "Calorias (kcal)", "Proteína (g)", "Hidratos (g)",
                 "Gordura (g)", "Fibra (g)", "Fonte", "Notas"],
    "Preferencias": ["Preferência / regra", "Detalhe"],
}
DATE_SHEETS = {"Registo", "Treinos"}

# Perfil: (rótulo, valor por omissão ou fórmula, nota). Linha = índice + 2.
PERFIL = [
    ("Nome (opcional)", None, "Só para personalizar as respostas."),
    ("Peso (kg)", None, "Atualizar sempre que se pesar."),
    ("Altura (cm)", None, ""),
    ("Idade (anos)", None, ""),
    ("Sexo (M/F)", None, "Usado na fórmula Mifflin-St Jeor."),
    ("Massa gorda (kg)", None, "Opcional (bioimpedância/DEXA). Se preenchida, usa Katch-McArdle."),
    ("Metabolismo basal (kcal)",
     '=IF(AND(ISNUMBER(B7),B7>0),ROUND(370+21.6*(B3-B7),0),'
     'IF(AND(ISNUMBER(B3),ISNUMBER(B4),ISNUMBER(B5)),'
     'ROUND(10*B3+6.25*B4-5*B5+IF(UPPER(B6)="M",5,-161),0),""))',
     "Calculado. Katch-McArdle com massa gorda; senão Mifflin-St Jeor."),
    ("Fator de atividade (sem treino)", 1.25, "1,2 sedentário; 1,3–1,4 trabalho de pé. Treinos somam à parte."),
    ("Gasto base diário (kcal)", '=IF(ISNUMBER(B8),ROUND(B8*B9,0),"")',
     "Basal × fator. Pode ser substituído por um valor fixo (ex.: dado por nutricionista)."),
    ("Défice alvo mín (kcal)", 500, ""),
    ("Défice alvo máx (kcal)", 750, ""),
    ("Proteína alvo mín (g)", '=IF(ISNUMBER(B3),ROUND(1.6*B3,0),"")', "1,6 g/kg por omissão; ajustar."),
    ("Proteína alvo máx (g)", '=IF(ISNUMBER(B3),ROUND(1.8*B3,0),"")', "1,8 g/kg por omissão; ajustar."),
    ("Fibra alvo (g)", 30, ""),
    ("Peso objetivo (kg)", None, ""),
    ("Data de início", None, "Primeiro dia do Resumo."),
    ("kcal por kg de peso", 7700, "Conversão défice → peso."),
]
P = {lab: i + 2 for i, (lab, _, _) in enumerate(PERFIL)}  # rótulo → linha


def norm(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()


def to_date(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)):
        return EPOCH + dt.timedelta(days=int(v))
    s = str(v).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def sheet(wb, name):
    for ws in wb.worksheets:
        if norm(ws.title) == norm(name):
            return ws
    sys.exit(f"Separador '{name}' não existe. Separadores: {', '.join(wb.sheetnames)}")


def header(ws, cols):
    bold = Font(bold=True)
    fill = PatternFill("solid", fgColor="DDEBF7")
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font, c.fill = bold, fill
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = max(12, min(40, len(h) + 4))
    ws.freeze_panes = "A2"


def build(path, inicio=None):
    wb = openpyxl.Workbook()
    res = wb.active
    res.title = "Resumo"
    for name in ("Registo", "Treinos", "Perfil", "Produtos", "Preferencias"):
        wb.create_sheet(name)

    # Registo
    ws = wb["Registo"]
    header(ws, HEAD["Registo"])
    ws.column_dimensions["C"].width = 36
    ws.column_dimensions["J"].width = 50
    dv = DataValidation(type="list", formula1='"' + ",".join(REFEICOES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("B2:B5000")
    for r in range(2, 5001):
        ws.cell(row=r, column=1).number_format = "dd/mm/yyyy"

    # Treinos
    ws = wb["Treinos"]
    header(ws, HEAD["Treinos"])
    ws.column_dimensions["C"].width = 36
    ws.column_dimensions["I"].width = 50
    for r in range(2, 2001):
        ws.cell(row=r, column=1).number_format = "dd/mm/yyyy"

    # Produtos / Preferências
    header(wb["Produtos"], HEAD["Produtos"])
    wb["Produtos"].column_dimensions["A"].width = 40
    ws = wb["Preferencias"]
    header(ws, HEAD["Preferencias"])
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 80

    # Perfil
    ws = wb["Perfil"]
    header(ws, ["Campo", "Valor", "Notas"])
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 70
    for lab, val, note in PERFIL:
        r = P[lab]
        ws.cell(row=r, column=1, value=lab)
        ws.cell(row=r, column=2, value=val)
        ws.cell(row=r, column=3, value=note)
    ws.cell(row=P["Data de início"], column=2).number_format = "dd/mm/yyyy"
    if inicio:
        ws.cell(row=P["Data de início"], column=2, value=inicio)
    ws.cell(row=P["kcal por kg de peso"] + 2, column=1, value=INSA)

    # Resumo
    ws = res
    b = lambda lab: f"Perfil!$B${P[lab]}"
    last = 5 + RESUMO_DIAS
    tops = [("A1", "Média calorias", "B1", "B"), ("A2", "Média proteína", "B2", "C"),
            ("A3", "Média défice", "B3", "G"), ("C1", "Média hidratos", "D1", "D"),
            ("C2", "Média gordura", "D2", "E"), ("C3", "Média fibra", "D3", "F")]
    for lc, lab, vc, col in tops:
        ws[lc] = lab
        ws[lc].font = Font(bold=True)
        ws[vc] = f'=IFERROR(ROUND(AVERAGE({col}6:{col}{last}),0),"")'
    cols = ["Data", "Calorias", "Proteína", "Hidratos", "Gordura", "Fibra", "Défice",
            "Défice vs alvo", "Proteína vs alvo", "Gasto total", "Treino (kcal líq.)"]
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=5, column=i, value=h)
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[get_column_letter(i)].width = 15
    ws.freeze_panes = "A6"
    reg = {"B": "E", "C": "F", "D": "G", "E": "H", "F": "I"}
    for r in range(6, last + 1):
        ws[f"A{r}"] = (f'=IF(ISNUMBER({b("Data de início")}),{b("Data de início")},"")' if r == 6
                       else f'=IF(ISNUMBER(A{r-1}),A{r-1}+1,"")')
        ws[f"A{r}"].number_format = "dd/mm/yyyy"
        for rc, src in reg.items():
            ws[f"{rc}{r}"] = (f'=IF(ISNUMBER($A{r}),IF(COUNTIF(Registo!$A:$A,$A{r})=0,"",'
                              f'SUMIF(Registo!$A:$A,$A{r},Registo!${src}:${src})),"")')
        ws[f"K{r}"] = f'=IF(ISNUMBER($A{r}),SUMIF(Treinos!$A:$A,$A{r},Treinos!$H:$H),"")'
        ws[f"J{r}"] = f'=IF(ISNUMBER(B{r}),{b("Gasto base diário (kcal)")}+K{r},"")'
        ws[f"G{r}"] = f'=IF(ISNUMBER(B{r}),J{r}-B{r},"")'
        ws[f"H{r}"] = f'=IF(ISNUMBER(G{r}),G{r}-{b("Défice alvo mín (kcal)")},"")'
        ws[f"I{r}"] = f'=IF(ISNUMBER(C{r}),C{r}-{b("Proteína alvo mín (g)")},"")'
    wb.save(path)


def last_row(ws):
    r = ws.max_row
    while r > 1 and all(c.value in (None, "") for c in ws[r]):
        r -= 1
    return r


def fmt(v):
    if isinstance(v, (dt.datetime, dt.date)):
        return to_date(v).isoformat()
    if isinstance(v, float):
        return f"{v:g}"
    return "" if v is None else str(v)


def conv(name, i, v):
    if name in DATE_SHEETS and i == 0 and isinstance(v, str):
        d = to_date(v)
        if d is None:
            sys.exit(f"Data inválida: {v!r} (usar AAAA-MM-DD)")
        return d
    return v


# ---------- perfil e resumo (cálculo em Python: openpyxl não avalia fórmulas) ----------

def perfil(wb):
    ws = sheet(wb, "Perfil")
    raw = {lab: ws.cell(row=r, column=2).value for lab, r in P.items()}
    v = dict(raw)
    peso, alt, idade = num(raw["Peso (kg)"]), num(raw["Altura (cm)"]), num(raw["Idade (anos)"])
    mg = num(raw["Massa gorda (kg)"])
    if isinstance(raw["Metabolismo basal (kcal)"], str) and raw["Metabolismo basal (kcal)"].startswith("="):
        if mg > 0 and peso:
            v["Metabolismo basal (kcal)"] = round(370 + 21.6 * (peso - mg))
        elif peso and alt and idade:
            s = 5 if norm(raw["Sexo (M/F)"] or "") == "m" else -161
            v["Metabolismo basal (kcal)"] = round(10 * peso + 6.25 * alt - 5 * idade + s)
        else:
            v["Metabolismo basal (kcal)"] = None
    gb = raw["Gasto base diário (kcal)"]
    if isinstance(gb, str) and gb.startswith("="):
        bm = v["Metabolismo basal (kcal)"]
        v["Gasto base diário (kcal)"] = round(bm * num(raw["Fator de atividade (sem treino)"] or 1.25)) if bm else None
    for lab, k in (("Proteína alvo mín (g)", 1.6), ("Proteína alvo máx (g)", 1.8)):
        if isinstance(raw[lab], str) and raw[lab].startswith("="):
            v[lab] = round(k * peso) if peso else None
    v["Data de início"] = to_date(raw["Data de início"])
    return v


def dia(wb, d, pf):
    tot = dict(kcal=0.0, prot=0.0, hc=0.0, gord=0.0, fibra=0.0)
    n = 0
    for row in sheet(wb, "Registo").iter_rows(min_row=2, values_only=True):
        if to_date(row[0]) == d:
            n += 1
            for k, i in zip(tot, range(4, 9)):
                tot[k] += num(row[i] if len(row) > i else 0)
    treino = sum(num(r[7]) for r in sheet(wb, "Treinos").iter_rows(min_row=2, values_only=True)
                 if len(r) > 7 and to_date(r[0]) == d)
    gb = pf["Gasto base diário (kcal)"]
    gasto = (gb or 0) + treino
    return dict(data=d.isoformat(), itens=n, **{k: round(x, 1) for k, x in tot.items()},
                treino=round(treino), gasto_base=gb, gasto=round(gasto),
                defice=round(gasto - tot["kcal"]) if n and gb else None)


def resumo(wb, a):
    pf = perfil(wb)
    gb = pf["Gasto base diário (kcal)"]
    if not gb:
        print("AVISO: Perfil incompleto (peso/altura/idade/sexo ou gasto base). Défice não calculado.")
    dmin, dmax = num(pf["Défice alvo mín (kcal)"]), num(pf["Défice alvo máx (kcal)"])
    pmin, pmax = pf["Proteína alvo mín (g)"], pf["Proteína alvo máx (g)"]
    if a.semana:
        d0 = to_date(a.semana)
        d0 -= dt.timedelta(days=d0.weekday())
        dias = [d0 + dt.timedelta(days=i) for i in range(7)]
    else:
        fim = to_date(a.data) if a.data else dt.date.today()
        dias = [fim - dt.timedelta(days=i) for i in reversed(range(a.dias))]
    print("data | itens | kcal | prot | HC | gord | fibra | treino líq. | gasto | défice")
    out = []
    for d in dias:
        x = dia(wb, d, pf)
        out.append(x)
        print(f"{x['data']} | {x['itens']} | {x['kcal']:g} | {x['prot']:g} | {x['hc']:g} | {x['gord']:g} | "
              f"{x['fibra']:g} | {x['treino']} | {x['gasto']} | {'' if x['defice'] is None else x['defice']}")
    x = out[-1]
    if gb and not a.semana:
        lo, hi = x["gasto"] - dmax - x["kcal"], x["gasto"] - dmin - x["kcal"]
        falta_p = f"{max(0, (pmin or 0) - x['prot']):.0f}" + (f"–{max(0, pmax - x['prot']):.0f}" if pmax else "")
        print(f"\nAlvo {x['data']}: comer {x['gasto'] - dmax:.0f}–{x['gasto'] - dmin:.0f} kcal; "
              f"faltam {max(0, lo):.0f}–{max(0, hi):.0f} kcal e {falta_p} g de proteína "
              f"(fibra {x['fibra']:g}/{num(pf['Fibra alvo (g)']):g} g).")
        if x["itens"] == 0:
            print("Ainda não há comida registada neste dia.")
    if a.semana:
        defs = [d["defice"] for d in out if d["defice"] is not None]
        if defs:
            kpk = num(pf["kcal por kg de peso"]) or 7700
            print(f"\nSemana {dias[0]}–{dias[-1]}: {len(defs)} dias com registo; défice total {sum(defs):.0f} kcal; "
                  f"média {sum(defs)/len(defs):.0f}/dia; ≈ {sum(defs)/kpk:.2f} kg.")
    print(f"\nPerfil: peso {pf['Peso (kg)']}, gasto base {gb}, défice alvo {dmin:g}–{dmax:g}, "
          f"proteína {pmin}–{pmax} g, objetivo {pf['Peso objetivo (kg)']} kg.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("criar"); c.add_argument("ficheiro"); c.add_argument("--inicio"); c.add_argument("--forcar", action="store_true")
    c = sp.add_parser("ler"); c.add_argument("ficheiro"); c.add_argument("separador"); c.add_argument("--ultimas", type=int, default=0)
    c = sp.add_parser("adicionar"); c.add_argument("ficheiro"); c.add_argument("separador"); c.add_argument("--json", required=True)
    c = sp.add_parser("atualizar"); c.add_argument("ficheiro"); c.add_argument("separador"); c.add_argument("linha", type=int)
    c.add_argument("--json", required=True); c.add_argument("--coluna", default="A")
    c = sp.add_parser("apagar"); c.add_argument("ficheiro"); c.add_argument("separador"); c.add_argument("linha", type=int)
    c = sp.add_parser("perfil"); c.add_argument("ficheiro"); c.add_argument("--definir", action="append", default=[])
    c = sp.add_parser("resumo"); c.add_argument("ficheiro"); c.add_argument("--data"); c.add_argument("--dias", type=int, default=1)
    c.add_argument("--semana")
    a = ap.parse_args()
    path = os.path.expanduser(a.ficheiro)

    if a.cmd == "criar":
        if os.path.exists(path) and not a.forcar:
            sys.exit(f"{path} já existe (usar --forcar para substituir).")
        build(path, to_date(a.inicio) if a.inicio else None)
        print(f"Criado: {path}")
        return

    wb = openpyxl.load_workbook(path)
    if a.cmd == "ler":
        ws = sheet(wb, a.separador)
        if norm(ws.title) == "resumo":
            print("O Resumo tem fórmulas que só o Excel/LibreOffice/Sheets calculam; usar o comando 'resumo'.")
            return
        n = last_row(ws)
        start = max(2, n - a.ultimas + 1) if a.ultimas else 2
        print("linha | " + " | ".join(fmt(c.value) for c in ws[1]))
        for r in range(start, n + 1):
            print(f"{r} | " + " | ".join(fmt(c.value) for c in ws[r]))
    elif a.cmd == "adicionar":
        ws = sheet(wb, a.separador)
        rows = json.loads(a.json)
        if rows and not isinstance(rows[0], list):
            rows = [rows]
        r0 = last_row(ws) + 1
        for k, row in enumerate(rows):
            for i, v in enumerate(row):
                ws.cell(row=r0 + k, column=i + 1, value=conv(ws.title, i, v))
        wb.save(path)
        print(f"Adicionadas {len(rows)} linhas em {ws.title}!A{r0}:{get_column_letter(max(len(r) for r in rows))}{r0 + len(rows) - 1}")
    elif a.cmd == "atualizar":
        ws = sheet(wb, a.separador)
        vals = json.loads(a.json)
        c0 = column_index_from_string(a.coluna.upper())
        for i, v in enumerate(vals):
            ws.cell(row=a.linha, column=c0 + i, value=conv(ws.title, c0 - 1 + i, v))
        wb.save(path)
        print(f"Atualizada {ws.title}!{a.coluna.upper()}{a.linha}: " + " | ".join(fmt(c.value) for c in ws[a.linha]))
    elif a.cmd == "apagar":
        ws = sheet(wb, a.separador)
        print("Apagada: " + " | ".join(fmt(c.value) for c in ws[a.linha]))
        ws.delete_rows(a.linha)
        wb.save(path)
    elif a.cmd == "perfil":
        ws = sheet(wb, "Perfil")
        for d in a.definir:
            lab, _, val = d.partition("=")
            match = ([l for l in P if norm(l) == norm(lab) or norm(l.split(" (")[0]) == norm(lab)]
                     or [l for l in P if norm(l).startswith(norm(lab))])
            if len(match) != 1:
                sys.exit(f"Campo ambíguo ou inexistente: {lab!r}. Campos: {', '.join(P)}")
            dv = to_date(val) if "data" in norm(match[0]) else None
            try:
                v = dv or (float(val.replace(",", ".")) if val.strip() else None)
            except ValueError:
                v = val
            ws.cell(row=P[match[0]], column=2, value=v)
            if dv:
                ws.cell(row=P[match[0]], column=2).number_format = "dd/mm/yyyy"
        if a.definir:
            wb.save(path)
        for lab, v in perfil(wb).items():
            print(f"{lab}: {fmt(v)}")
    elif a.cmd == "resumo":
        resumo(wb, a)


if __name__ == "__main__":
    main()
