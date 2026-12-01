# Estimativa de calorias de treino

As calorias do relógio são um modelo (±15–20%), mesmo com banda de peito. Se o utilizador preferir outra regra (ex.: aceitar o relógio tal como está, ou um corte geral), guardá-la em `Preferencias` e segui-la.

## Regras
- **Registar** em `Treinos`: kcal do relógio (coluna G) e kcal líquidas (coluna H); só H entra no gasto.
- **Líquidas = total do relógio − duração (min) × gasto em repouso** (~1,4 kcal/min, ou metabolismo basal ÷ 1440). Em corridas, ≈ "líquido do relógio".
- **Corrida**: confirmar com ~1 kcal/kg/km bruto; líquido = bruto − ~2 kcal/min.
- **HIIT, circuitos, CrossFit, Hyrox, AMRAP, treino de força**: registar ~75% do líquido do relógio (os relógios sobrestimam). Ex.: 46 min, 394 no relógio → líquido ~330 → registar ~245.
- **Natação**: o relógio sobrestima ~40%. Recuperação muito leve (FC 80–110): ~60–160 kcal. Natação moderada: MET ~6 (crawl) nos minutos efetivos a nadar, menos o repouso (ex.: 26 min, 97 kg → ~215).
- **Ciclismo, caminhada, outros**: líquido do relógio; com potenciómetro, kJ ≈ kcal.
- **EPOC (gasto pós-treino)**: não somar. Em força/HIIT são ~5–15% das kcal do treino, dentro da margem de erro.
- **Aquecimento**: se o relógio tiver voltas, excluir aquecimento/arrefecimento do bloco principal quando fizer sentido.
- Treino em dois blocos no mesmo dia (corrida + HIIT): uma linha por bloco.

## Calculadora
```bash
python3 -I scripts/treino_calc.py --tipo corrida --min 48 --km 9.32 --relogio 815 --peso 80
python3 -I scripts/treino_calc.py --tipo hiit --min 46 --relogio 394
python3 -I scripts/treino_calc.py --tipo natacao --min 26 --peso 80 --relogio 375
```
Usar `--basal` com o metabolismo basal do Perfil para um repouso mais exato.

## Dados
- Pedir screenshots do relógio/app (resumo, voltas, FC) se não houver um conector (Garmin, Strava, etc.) ligado.
- Para WOD, anotar rondas (ex.: "5 rondas A, 4 B, 2 + 15 reps C") nas Notas.

## Combustível durante o treino
- Pré/intra (banana, gel, barra) → refeição **Snack**, com kcal e HC do rótulo.
