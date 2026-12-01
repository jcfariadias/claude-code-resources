# registo-alimentar

Plugin para Claude que regista refeições, treinos e macros numa **folha de cálculo tua** e dá o balanço do dia (kcal, proteína, fibra, défice) e da semana.

- Funciona com **Google Sheets**, **Excel / Microsoft 365** ou um **ficheiro `.xlsx` local** (Excel desktop, LibreOffice, Numbers, ou numa pasta do OneDrive/Google Drive/Dropbox).
- Inclui a **tabela INSA** de composição de alimentos (Portugal) e uma lista inicial de rótulos (Mercadona/Hacendado, Continente).
- Lê fotos de rótulos e screenshots de treinos; estima calorias de corrida, HIIT/Hyrox/força e natação.
- Responde em português europeu (ou na língua em que escreveres).

## Instalação

Claude Code:
```
/plugin marketplace add jcfariadias/claude-code-resources
/plugin install registo-alimentar@claude-code-resources
```

Claude (Cowork / claude.ai): adicionar o marketplace `jcfariadias/claude-code-resources` nas definições de plugins, ou carregar a pasta `plugins/registo-alimentar` como plugin.

## Primeira utilização

Diz algo como *"quero começar um registo alimentar"* ou simplesmente *"ao almoço comi…"*. Na primeira vez o Claude:

1. Pergunta que aplicação queres usar (Google Sheets, Excel 365 ou ficheiro local).
2. Cria a folha a partir do modelo [`templates/registo-alimentar-modelo.xlsx`](skills/registo-alimentar/templates/registo-alimentar-modelo.xlsx) — ou importas tu o modelo e dás-lhe o link.
3. Pede peso, altura, idade, sexo e objetivo e preenche o separador **Perfil** (metabolismo basal, gasto base, alvos de défice/proteína/fibra calculados; tudo editável).
4. Guarda onde está a folha (instruções do projeto/`CLAUDE.md` ou `~/.config/registo-alimentar/config.json`).

Tudo o que é pessoal (perfil, produtos, preferências como "peso a massa cozinhada" ou o plano do nutricionista) fica **na tua folha**, não no plugin.

## Requisitos

| Backend | Precisa de |
|---|---|
| Google Sheets | Conectores Google Sheets e Google Drive ligados |
| Excel / Microsoft 365 | Um conector/MCP do Microsoft 365 com acesso a Excel, ou o ficheiro sincronizado localmente |
| Ficheiro local | Python 3 + `openpyxl` (`pip install openpyxl`) |

A pesquisa na tabela INSA também usa `openpyxl`.

## Conteúdo

- `skills/registo-alimentar/SKILL.md` — instruções do fluxo.
- `skills/registo-alimentar/references/` — configuração, estrutura da folha, perfil e objetivos, treinos, produtos, tabela INSA.
- `skills/registo-alimentar/scripts/insa_lookup.py` — pesquisa na tabela INSA.
- `skills/registo-alimentar/scripts/treino_calc.py` — kcal líquidas de treino.
- `skills/registo-alimentar/scripts/folha_local.py` — backend `.xlsx` local e gerador do modelo.
- `skills/registo-alimentar/templates/registo-alimentar-modelo.xlsx` — modelo da folha.

## Aviso

Estimativas para acompanhamento pessoal; não substituem aconselhamento médico ou de nutricionista.

## Versões

- **0.3.0** — Versão pública: sem dados pessoais; backends Google Sheets, Excel 365 e `.xlsx` local; modelo de folha compatível com qualquer aplicação; perfil, produtos e preferências na folha do utilizador; calculadora de treino com peso/basal configuráveis.
- **0.2.0** — Versão pessoal inicial (Google Sheets).

## Fonte dos dados

Fonte: Base de Dados da Composição de Alimentos. Instituto Nacional de Saúde Doutor Ricardo Jorge, I. P.- INSA. v 7.1 - 2026. Os dados INSA são redistribuídos segundo as condições de utilização do INSA e não estão abrangidos pela licença MIT do código.
