# Perfil, gasto e objetivos

Fonte de verdade: separador **Perfil** da folha do utilizador. Este ficheiro explica os cálculos.

## Gasto
- **Metabolismo basal** (Perfil!B8):
  - Com massa gorda (bioimpedância/DEXA): Katch-McArdle = 370 + 21,6 × massa magra (peso − massa gorda).
  - Sem massa gorda: Mifflin-St Jeor = 10 × peso + 6,25 × altura − 5 × idade + 5 (homens) / −161 (mulheres).
- **Gasto base diário** (Perfil!B10) = basal × fator de atividade sem treino (1,2 sedentário; 1,25 por omissão; 1,3–1,4 trabalho de pé/muitos passos). Os treinos somam à parte, por isso não usar fatores altos.
- Se um nutricionista/médico der um gasto base, escrever esse valor fixo em B10 (substitui a fórmula) e anotar em `Preferencias`.
- Gasto do dia = gasto base + kcal líquidas de treino. Défice = gasto − ingerido.
- A folha aplica B10 a todos os dias: alterar o gasto base muda retroativamente os défices passados. Dizê-lo quando o utilizador o mudar.
- Reavaliar o gasto base quando o peso mudar 3–4 kg (atualizar o peso em B3; as fórmulas recalculam).

## Alvos por omissão (ajustáveis no Perfil)
- Défice 500–750 kcal/dia (≈ 0,5–0,7 kg/semana). Para pessoas mais leves ou perto do objetivo, propor 300–500.
- Proteína 1,6–1,8 g/kg. Com excesso de peso elevado, usar ~1,2–1,5 g/kg do peso atual ou ~2 g/kg de massa magra; sugerir ajustar B13/B14.
- Fibra ≥ 30 g/dia (insistir em legumes, leguminosas, fruta).
- Défice para manutenção/ganho: o utilizador pode pôr alvos negativos (excedente).

## Balanço semanal
- Semana (segunda a domingo) = soma dos défices diários; 7.700 kcal ≈ 1 kg (Perfil!B18).
- Mostrar também um cenário conservador (ex.: gasto base −10%), porque as estimativas de gasto têm erro de ±10–15%.
- Défices > 1.000 kcal repetidos: desaconselhar. Um dia isolado com treino pesado é aceitável.

## Projeção até ao peso objetivo
- Recalcular sempre com o peso atual e a média real dos défices dos últimos 7–14 dias: semanas ≈ (peso − objetivo) × 7.700 / (média diária × 7).
- Avisar que a perda real abranda à medida que o peso desce (o gasto base também desce) e que a balança oscila com água.

## Suplementos e saúde
- Se o utilizador registar suplementos/medicação em `Preferencias`, apenas tê-los em conta; não sugerir mudanças de dose nem novos suplementos. Remeter para o médico/nutricionista.
