---
id: protocolo-13-construcao-do-prompt
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Construção do Prompt

Organize instruções em blocos estáveis: identificação/perfil; contagem exata e ordem; referências compositivas aproximadas; função e câmera; referências por papel/ID; identidades e figurinos; ambiente/continuidade/estados; detalhes de cada painel; falas/SFX literais; restrições negativas e estado final.

Use sujeito + verbo + alvo + consequência visual. Evite pronomes ambíguos, roster misturado, direções conflitantes e instrução vaga. Diferencie elenco global de quem aparece em cada quadro. Reitere traço de identidade/roupa onde necessário. Língua do prompt pode ser ajustada para capacidade da ferramenta; textos que aparecem na imagem permanecem exatamente no idioma aprovado.

Não prometa suportes que não foram testados: sementes, pesos, máscaras, coordenadas, referência de layout, edição local ou aspect ratio. Mantenha mapa de correspondência com storyboard e manifesto; não use prompts para esconder mudança de história.

## Versão 1.1 — Fonte e fidelidade do prompt
No cabeçalho do prompt registre ID/versão/limites da fonte e autorização. Antes de enviar, confirme a correspondência storyboard→prompt para cada ID de evento/fala/SFX e quadro. Preserve ordem causal e distinção entre texto imprimível, nota editorial e restrição.

Registre o prompt realmente transmitido e a lista de referências enviadas quando disponíveis. Não afirmar prompt ou arquivo enviado a partir de referência apenas listada no storyboard. Resuma detalhes não essenciais, nunca identidade, roupa por peça, lateralidade, estado, ação, escala narrativa, texto ou restrição. Remova instruções conflitantes antes de gerar.

## Versão 1.2 — Perfil visual compacto e persistente
No prompt, identifique por ID o perfil ativo de cada personagem e associe explicitamente as referências vigentes de identidade, figurino, penteado e forma. Inclua peças e elementos essenciais, fontes/validade e estado para todos os personagens presentes ou em retorno. Informe quais elementos mudaram e qual transição autoriza a mudança; se não houve transição, repita o estado herdado e proíba substituir/remover. Reforce penteado estrutural e roupa por peça nos painéis em que isso seja visualmente importante. Não simplifique estado visual essencial.

## Versão 1.3 — Direção visual no prompt
Inclua em bloco compacto a intenção/emoção, foco, acontecimento principal, ritmo, hierarquia/painel dominante, contagem exata, ordem, composição e medidas aproximadas quando úteis, câmera essencial, sobreposições autorizadas, espaço de texto e intenção de repetição. Distinga referência de identidade/figurino/estado/ambiente/estilo/continuidade da referência de composição da página atual. Transmita características críticas no prompt efetivamente enviado; a página anterior não é molde. Reserve liberdade à renderização, luz compatível, profundidade, atuação natural e proporções dos painéis sem alterar storyboard/cânone.

## Prompt e fingerprint v1.4
Monte blocos individuais por personagem/painel com ID, perfil, referência, âncoras visíveis, posição, ação, expressão, figurino e estado; preserve texto, contagem, ordem e intenção compositiva do storyboard. Coordenadas e proporções são guias e podem variar sem consequência material. Grave texto preparado/hash no JSON. Se o pedido mudar, refaça PGG e fingerprint. Não chame ferramenta com gate BLOQUEADO.

## Prompt e transmissão v1.6
Inclua ASL aprovado separado dos blocos VIL de personagem e separe elenco global de `expected_cast_ids` por painel. Prepare `text_items` com fonte literal e superfície visível formatada. Antes da chamada, preserve prompt final em UTF-8 e valide seu hash. Depois, registre texto efetivamente transmitido, hash, IDs e hashes das referências anexadas/transmitidas; esses dados entram no fingerprint. Mudança de ferramenta, modo, prompt ou anexos exige novo `validate`.
