---
name: registo-alimentar
description: This skill should be used when the user says what they ate or will eat ("hoje comi", "almoço", "lanche", "jantar", "ceia", "comi", "vou comer", "plano vai ser", "I ate", "for lunch"), sends a food-label or workout screenshot, reports a workout (corrida, HIIT, Hyrox, natação, ginásio), asks about calories, protein, macros, fibre, their calorie deficit, the weekly balance or when they will reach their goal weight, or wants to set up a food log. It logs meals and workouts to the user's own spreadsheet (Google Sheets, Excel/Microsoft 365 or a local .xlsx file) using the bundled INSA food composition table and product labels.
---

# Registo alimentar

Responder em **português europeu** (ou na língua em que o utilizador escrever), direto e conciso. Resposta tipo, por esta ordem:

1. Tabela curta com o que foi registado (kcal e proteína por item, total da refeição).
2. Pressupostos assumidos (uma linha: o que é estimativa e o que falta confirmar).
3. **Dia**: comido (kcal, proteína, fibra), gasto estimado, défice, o que falta em kcal e proteína.
4. Uma sugestão concreta para a próxima refeição.

## 0. Antes de tudo: onde está a folha

Cada pessoa tem a sua folha. Procurar a configuração por esta ordem:

1. Instruções do projeto / `CLAUDE.md` / memória com uma linha do tipo
   `Registo alimentar: backend=google-sheets id=<ID>` (ou `backend=excel-365 ...`, `backend=local ficheiro=<caminho>`).
2. Ficheiro `~/.config/registo-alimentar/config.json` (`{"backend": "...", "id": "...", "ficheiro": "...", "url": "..."}`).
3. Se não houver nada: fazer a **configuração inicial** (ver `references/configuracao.md`): perguntar que aplicação usa, criar a folha a partir do modelo, preencher o Perfil e guardar a configuração. Não inventar IDs nem criar folhas novas sem o utilizador pedir.

Backends (pormenores em `references/configuracao.md`):

| Backend | Como ler/escrever |
|---|---|
| `google-sheets` | Conector Google Sheets (`get_values`, `append_values`, `update_values`). Carregar as ferramentas com ToolSearch se estiverem diferidas. |
| `excel-365` | Conector/MCP do Microsoft 365 / OneDrive / Excel disponível na sessão. Sem conector: usar o ficheiro sincronizado localmente (backend `local`). |
| `local` | `python3 -I scripts/folha_local.py ...` sobre um `.xlsx` (Excel, LibreOffice, Numbers, pasta do OneDrive/Drive/Dropbox). Requer `openpyxl`. |

Se o conector necessário não estiver ligado, pedir ao utilizador para o ligar (ou propor o backend `local`).

## A folha (igual em todos os backends)

Modelo: `templates/registo-alimentar-modelo.xlsx` (importável em Google Sheets, Excel, LibreOffice, Numbers). Estrutura em `references/modelo-folha.md`.

| Separador | Conteúdo |
|---|---|
| **Resumo** | Médias no topo (B1:B3 calorias/proteína/défice; D1:D3 hidratos/gordura/fibra). Linha 5 = cabeçalho; uma linha por dia a partir da Data de início do Perfil (fórmulas `SUMIF`). Colunas A–K: Data, Calorias, Proteína, Hidratos, Gordura, Fibra, Défice, Défice vs alvo, Proteína vs alvo, Gasto total, Treino (kcal líq.). Um dia só tem valores quando tem comida registada. |
| **Registo** | Uma linha por alimento. A–J: Data, Refeição, Alimento, Quantidade, Calorias (kcal), Proteína (g), Hidratos (g), Gordura (g), Fibra (g), Notas. |
| **Treinos** | A–I: Data, Tipo, Descrição, Duração (min), Distância (km), FC média, Kcal relógio, Kcal líquidas (estimativa), Notas. O Resumo soma a coluna H. |
| **Perfil** | Campo/Valor/Notas: peso, altura, idade, sexo, massa gorda, metabolismo basal (calculado), fator de atividade, **gasto base diário (B10)**, défice alvo (B11:B12), proteína alvo (B13:B14), fibra alvo, peso objetivo, data de início (B17), kcal/kg. Fonte de verdade. |
| **Produtos** | Produtos próprios do utilizador (rótulos, receitas da casa): valores por porção base. |
| **Preferencias** | Convenções pessoais (ex.: "pesos de arroz/massa são em cozinhado", "pouca gordura = spray, não somar", plano do nutricionista). Ler no início e respeitar. |

Refeições (dropdown): Pequeno-almoço, Almoço, Lanche, Jantar, Sobremesa, Ceia, Snack.

**Datas**: escrever como **número de série** (dias desde 30/12/1899; 01/12/2026 = 46357) nos conectores — funciona em Google Sheets e Excel em qualquer locale. No backend `local`, passar `AAAA-MM-DD`. Números normais (`2.5`). Se for preciso escrever fórmulas via conector, ver o locale da folha (locales com vírgula decimal, ex. pt_PT, usam `;` entre argumentos).

## Fluxo

1. Ler `Preferencias`, `Perfil` e o fim de `Registo` antes de escrever (o utilizador também edita a folha). Ler `Produtos` quando o alimento puder lá estar.
2. Calcular kcal, proteína, hidratos, gordura e fibra de cada alimento (ver "Fontes").
3. Alimentos novos: acrescentar ao fim de `Registo` (uma chamada com todas as linhas da refeição; Sheets: `append_values` em `Registo!A1:J1`; local: `folha_local.py adicionar FICHEIRO Registo --json '[[...]]'`). Treinos: `Treinos!A1:I1`.
4. Correções: atualizar a linha existente (normalmente D:J); nunca duplicar. Para achar a linha, ler o intervalo recente (a escrita anterior indica o intervalo).
5. Totais do dia: Sheets/Excel → ler a linha do dia em `Resumo!A:K`; local → `folha_local.py resumo FICHEIRO --data AAAA-MM-DD`. Usar esses totais (não somar de cabeça).
6. Se o dia ainda não tiver comida (só treino), usar gasto base + treino e dizer que ainda não há comida registada.
7. Perfil incompleto (sem gasto base): registar na mesma, dizer que o défice não pode ser calculado e pedir os dados em falta.

## Regras de registo

- **"Vou comer / vou tentar / plano vai ser…"** → registar como comido e dizer que se assumiu isso; corrigir se mudar.
- **Refeição**: deduzir pela ordem da mensagem e pela hora das fotos/treinos. Pré e intratreino (banana, gel) → **Snack**. Uma ceia confirmada no dia seguinte leva a data do dia em que foi comida.
- **Quantidades vagas**: assumir um valor razoável (pão ≈ 50 g, banana média ≈ 115 g, 1 fatia de queijo ≈ 20 g, café sem açúcar = 0), registar a suposição nas Notas e perguntar só se mudar muito o total.
- **Receitas da casa**: somar os ingredientes e dividir pela porção comida. Ingredientes sem peso: assumir e dizer. Se for repetir (cozinha em bulk), guardar os valores por 100 g em `Produtos` e reutilizar.
- **Foto de rótulo**: ler os valores por 100 g/ml e por porção. Se a foto estiver rodada ou desfocada, rodar/recortar com `python3 -I` + PIL e voltar a ler; se um campo estiver ilegível, dizê-lo e confirmar que a soma das macros bate com as kcal. Guardar o produto em `Produtos`.
- **Cru vs cozinhado**: rótulos de massa seca/arroz são de peso seco; massas frescas recheadas (tortellini, ravioli) de peso cru. Se o utilizador não tiver uma preferência guardada, perguntar **uma vez** se pesa cozinhado ou cru e guardar a resposta em `Preferencias`. Conversões: massa/arroz cozido ≈ 43% do peso em seco (150 g cozido ≈ 65 g seco); massa fresca recheada pesada cozinhada → valores do rótulo ÷ ~1,15.
- **Gordura de cozinhar**: se não for dita, perguntar ou assumir e dizer (spray ≈ desprezável; 1 c. sopa de azeite ≈ 10 g ≈ 90 kcal).
- Sem quantidade (ex.: foto de um pacote): perguntar a quantidade e registar logo que responda.

## Fontes (por esta ordem)

1. **Valor dado pelo utilizador** (foto do rótulo, número que consultou): manda sempre.
2. **Separador `Produtos`** do utilizador.
3. **Tabela INSA** (incluída) para alimentos genéricos. A partir da pasta desta skill:
   ```bash
   python3 -I scripts/insa_lookup.py "frango grelhado"
   python3 -I scripts/insa_lookup.py banana --grams 115
   python3 -I scripts/insa_lookup.py --code 250
   ```
   Escolher a entrada que melhor corresponde ao modo de preparação. Pesquisar em português, no singular, com e sem acentos (curgete, couve-galega, esparguete).
4. **`references/produtos.md`**: valores de rótulo já recolhidos (sobretudo Mercadona/Hacendado e Continente) e lacunas do INSA.
5. Site da loja/FatSecret ou valores típicos da categoria: dizer que é estimativa.

Nas **Notas** indicar sempre a origem ("INSA: …", "Rótulo: …", "estimativa") e os pressupostos. Não dar números de memória quando há fonte melhor.

## Gasto, défice e semana

- Cálculos, alvos e projeções: `references/perfil-e-objetivos.md`. Treinos: `references/treinos.md`.
- Gasto do dia = gasto base (Perfil) + kcal líquidas de treino. Ingestão para o alvo = gasto − défice alvo (máx…mín).
- No fim de cada resposta sobre o dia: "faltam X a Y kcal e Z g de proteína".
- **Balanço semanal** (segunda a domingo): somar os défices, converter com kcal/kg do Perfil (7.700), mostrar também um cenário conservador. Local: `folha_local.py resumo FICHEIRO --semana AAAA-MM-DD`.
- Défice < 300 kcal: avisar e sugerir cortar snacks doces, não proteína. Défices > 1.000 kcal isolados com treino longo são aceitáveis; repetidos prejudicam recuperação e massa muscular: dizê-lo. Com fome ou pouca energia, sugerir comer (proteína + volume) em vez de aguentar.

## Treinos (resumo)

- Corrida: líquido do relógio; confirmar com ~1 kcal/kg/km.
- HIIT / CrossFit / Hyrox / AMRAP / força: ~75% do líquido do relógio.
- Natação: o relógio sobrestima ~40%; estimar por MET.
- EPOC: não somar.
- Calculadora: `python3 -I scripts/treino_calc.py --tipo corrida --min 48 --km 9.32 --relogio 815 --peso <Perfil>`.
- Sem dados: pedir screenshot do relógio/app (resumo, voltas, FC).

## Aconselhamento

- Dizer sempre o que falta para o resto do dia e sugerir opções concretas com o que o utilizador costuma ter (`Produtos`, histórico do `Registo`).
- Não cortar hidratos por sistema; em dias de treino longo ou intervalos, hidratos à volta do treino e uma refeição a sério logo depois.
- "Posso comer X?" → impacto em kcal/proteína face ao que falta do dia, sem sermão.
- Se houver um plano de nutricionista em `Preferencias`, segui-lo e comparar com ele.
- **Não** dar conselhos médicos nem mudar doses de suplementos/medicação; remeter para o profissional de saúde. Se houver sinais de distúrbio alimentar ou défices extremos persistentes, dizê-lo com cuidado e sugerir apoio profissional.
