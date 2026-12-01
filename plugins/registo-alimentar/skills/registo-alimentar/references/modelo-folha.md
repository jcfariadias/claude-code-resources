# Estrutura da folha (modelo)

Usar para recriar a folha à mão/pelo conector, ou para migrar uma folha antiga. O ficheiro `templates/registo-alimentar-modelo.xlsx` já tem tudo isto; para o regenerar: `python3 -I scripts/folha_local.py criar modelo.xlsx`.

## Registo (linha 1 = cabeçalho)
`Data | Refeição | Alimento | Quantidade | Calorias (kcal) | Proteína (g) | Hidratos (g) | Gordura (g) | Fibra (g) | Notas`
- A em formato data; B com validação de lista: `Pequeno-almoço,Almoço,Lanche,Jantar,Sobremesa,Ceia,Snack`.

## Treinos
`Data | Tipo | Descrição | Duração (min) | Distância (km) | FC média | Kcal relógio | Kcal líquidas (estimativa) | Notas`

## Produtos
`Produto | Porção base | Calorias (kcal) | Proteína (g) | Hidratos (g) | Gordura (g) | Fibra (g) | Fonte | Notas`
- Porção base: `100 g`, `100 ml`, `1 un. (40 g)`…

## Preferencias
`Preferência / regra | Detalhe`

## Perfil (A = campo, B = valor, C = notas)

| Linha | Campo | B (valor ou fórmula) |
|---|---|---|
| 2 | Nome (opcional) | |
| 3 | Peso (kg) | |
| 4 | Altura (cm) | |
| 5 | Idade (anos) | |
| 6 | Sexo (M/F) | |
| 7 | Massa gorda (kg) | opcional |
| 8 | Metabolismo basal (kcal) | `=IF(AND(ISNUMBER(B7),B7>0),ROUND(370+21.6*(B3-B7),0),IF(AND(ISNUMBER(B3),ISNUMBER(B4),ISNUMBER(B5)),ROUND(10*B3+6.25*B4-5*B5+IF(UPPER(B6)="M",5,-161),0),""))` |
| 9 | Fator de atividade (sem treino) | 1,25 |
| 10 | Gasto base diário (kcal) | `=IF(ISNUMBER(B8),ROUND(B8*B9,0),"")` ou valor fixo |
| 11 | Défice alvo mín (kcal) | 500 |
| 12 | Défice alvo máx (kcal) | 750 |
| 13 | Proteína alvo mín (g) | `=IF(ISNUMBER(B3),ROUND(1.6*B3,0),"")` |
| 14 | Proteína alvo máx (g) | `=IF(ISNUMBER(B3),ROUND(1.8*B3,0),"")` |
| 15 | Fibra alvo (g) | 30 |
| 16 | Peso objetivo (kg) | |
| 17 | Data de início | data |
| 18 | kcal por kg de peso | 7700 |

## Resumo
- A1:A3 / C1:C3 rótulos; B1 `=IFERROR(ROUND(AVERAGE(B6:B371),0),"")` (idem B2←C, B3←G, D1←D, D2←E, D3←F).
- Linha 5: `Data | Calorias | Proteína | Hidratos | Gordura | Fibra | Défice | Défice vs alvo | Proteína vs alvo | Gasto total | Treino (kcal líq.)`
- A6 `=IF(ISNUMBER(Perfil!$B$17),Perfil!$B$17,"")`; A7 em diante `=IF(ISNUMBER(A6),A6+1,"")` (366 linhas, até 371).
- B6 `=IF(ISNUMBER($A6),IF(COUNTIF(Registo!$A:$A,$A6)=0,"",SUMIF(Registo!$A:$A,$A6,Registo!$E:$E)),"")`; C←F, D←G, E←H, F←I.
- K6 `=IF(ISNUMBER($A6),SUMIF(Treinos!$A:$A,$A6,Treinos!$H:$H),"")`
- J6 `=IF(ISNUMBER(B6),Perfil!$B$10+K6,"")`; G6 `=IF(ISNUMBER(B6),J6-B6,"")`
- H6 `=IF(ISNUMBER(G6),G6-Perfil!$B$11,"")`; I6 `=IF(ISNUMBER(C6),C6-Perfil!$B$13,"")`
- Passado um ano, copiar a última linha para baixo.

Fórmulas escritas aqui com `,` (inglês). Em locales com vírgula decimal (pt_PT, es_ES…), ao escrevê-las à mão usar `;`. Ao importar o `.xlsx` a aplicação converte sozinha.
