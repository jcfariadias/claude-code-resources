# Configuração inicial

Fazer isto só quando não houver configuração (ver SKILL.md, secção 0). Perguntar o mínimo, numa mensagem.

## 1. Escolher a aplicação

Perguntar onde quer guardar o registo:

| Opção | Backend | Requisitos |
|---|---|---|
| Google Sheets | `google-sheets` | Conectores Google Sheets (e Google Drive para criar/encontrar o ficheiro). |
| Excel / Microsoft 365 (OneDrive, SharePoint) | `excel-365` | Um conector/MCP do Microsoft 365 com acesso a livros Excel. Sem conector: usar o ficheiro numa pasta sincronizada do OneDrive com o backend `local`. |
| Ficheiro no computador (Excel desktop, LibreOffice, Numbers, ou pasta do Drive/OneDrive/Dropbox) | `local` | Python 3 com `openpyxl` (`pip install openpyxl`). Fechar o ficheiro na aplicação antes de o Claude escrever. |

Se já tiver uma folha antiga com outra estrutura, propor copiar os dados para o modelo (mapear colunas) em vez de adaptar a skill.

## 2. Criar a folha a partir do modelo

O modelo é `templates/registo-alimentar-modelo.xlsx` (gerado por `scripts/folha_local.py criar`). Só usa funções comuns (`SUMIF`, `COUNTIF`, `IF`, `ISNUMBER`, `AVERAGE`, `IFERROR`, `ROUND`), por isso funciona em qualquer aplicação e locale.

- **Google Sheets**: o utilizador abre sheets.new → Ficheiro → Importar → Carregar → escolhe o `.xlsx` → "Substituir folha de cálculo". (Alternativa: carregar o `.xlsx` para o Drive e "Abrir com Google Sheets".) Depois envia o link; o ID é a parte entre `/d/` e `/edit`.
- **Excel 365**: carregar o `.xlsx` para o OneDrive/SharePoint e abrir no Excel; dar ao Claude o caminho/link que o conector usar.
- **Local**: `python3 -I scripts/folha_local.py criar "~/Documentos/Registo alimentar.xlsx" --inicio AAAA-MM-DD`.

Se o Claude não conseguir entregar o ficheiro do modelo (ex.: sem acesso ao sistema de ficheiros), criar os separadores e cabeçalhos pelo conector seguindo `references/modelo-folha.md`.

## 3. Preencher o Perfil

Pedir: peso, altura, idade, sexo, peso objetivo, data de início (hoje por omissão). Opcional: massa gorda (bioimpedância), fator de atividade, gasto base fixo (se um nutricionista o deu), alvos de défice/proteína diferentes.

- Conectores: `update_values` em `Perfil!B2:B17` (só as células de entrada; **não** escrever por cima das fórmulas B8, B10, B13, B14, a não ser que o utilizador queira um valor fixo).
- Local: `folha_local.py perfil FICHEIRO --definir "Peso=80" --definir "Altura=175" --definir "Idade=35" --definir "Sexo=M" --definir "Peso objetivo=75" --definir "Data de início=2026-12-01"`.

Perguntar também (e guardar em `Preferencias`, uma linha cada): pesa massa/arroz cozinhados ou crus? como cozinha (spray, azeite medido)? tem plano de nutricionista? onde costuma comprar?

## 4. Guardar a configuração

Propor uma destas (a primeira que funcionar no ambiente):

- Linha nas instruções do projeto / `CLAUDE.md` / memória:
  `Registo alimentar: backend=google-sheets id=<ID> url=<link>`
  `Registo alimentar: backend=excel-365 ficheiro=<caminho ou link>`
  `Registo alimentar: backend=local ficheiro=/caminho/Registo alimentar.xlsx`
- `~/.config/registo-alimentar/config.json`:
  ```json
  {"backend": "local", "ficheiro": "~/Documentos/Registo alimentar.xlsx"}
  ```

Confirmar no fim com um resumo do Perfil (basal, gasto base, alvos) e perguntar se quer ajustar.

## Notas por backend

- **Google Sheets**: `append_values` com `valueInputOption` USER_ENTERED; datas como número de série. Se o locale da folha usar vírgula decimal, fórmulas escritas pelo conector usam `;`.
- **Excel 365**: os nomes das ferramentas variam conforme o conector; procurar com ToolSearch ("excel", "workbook", "onedrive", "microsoft"). Usar intervalos com o nome do separador (`Registo!A:J`) e datas como número de série.
- **Local**: o Resumo tem fórmulas que só a aplicação calcula; o Claude usa `folha_local.py resumo`, que faz o mesmo cálculo em Python. Se o ficheiro estiver aberto no Excel (Windows), a escrita pode falhar ou ser perdida: pedir para fechar.
