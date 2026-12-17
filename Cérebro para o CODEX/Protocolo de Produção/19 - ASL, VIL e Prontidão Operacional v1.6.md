---
id: protocolo-19-asl-vil-prontidao-v16
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, identidade-visual, asl, vil, prontidao]
---

# ASL, VIL e Prontidão Operacional — v1.6

Este módulo integra a identidade artística, a identidade dos personagens e o gate operacional. Aplica-se junto aos módulos [[Protocolo de Produção/13 - Direção Artística, Ritmo e Composição Narrativa]], [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]] e [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]]. Em conflito sobre ASL, entrega de referências ou prontidão, este módulo rege a v1.6.

## 1. ASL — Art Style Lock

O ASL é um perfil editorial/artístico versionado, independente da VIL de cada personagem. Ele descreve acabamento visual, sem definir cânone ou composição narrativa.

| Domínio do ASL | Registra |
|---|---|
| `line_style` | desenho, variação e caráter do traço |
| `line_weight_finish` | espessura, contorno, limpeza e acabamento das linhas |
| `shading` / `contrast` | técnica de sombra e nível de contraste |
| `textures` | tratamento de superfícies e granulação |
| `palette_color_grading` / `lighting` | paleta, gradação e tratamento de luz |
| `detail_density` | densidade de detalhe por plano, sem exigir detalhe onde a cena não comporta |
| `typography` / `speech_bubbles` | letras, balões, caudas, margens e legibilidade |
| `headers` / `page_numbers` / `editorial_identity` | cabeçalho, fólio e linguagem editorial |

O manifesto registra `profile_id`, `version`, `sha256`, domínios, referências próprias e estado de aprovação. O SHA-256 do ASL é calculado sobre o JSON canônico de `profile_id`, `version`, `compatible_protocol_version`, `control_domains`, `controls` e `style_reference_ids`, com chaves ordenadas, UTF-8, sem espaços extras e sem campos de aprovação. `braincheck.py` recalcula esse hash e bloqueia alteração não atualizada. Uma proposta sem aprovação recebe `PENDING_AUTHOR_APPROVAL`; não pode liberar geração. O ASL só fica `APPROVED` com evidência de aprovação explícita do autor e hash verificável.

As referências do ASL usam finalidade `STYLE`, sem `character_id`, e não substituem fontes canônicas de personagem. Folhas compostas de personagens não viram referências de estilo automaticamente. Não trate exemplos, prompts, imagens de personagem ou páginas anteriores como seleção tácita do estilo final. Veja [[Protocolo de Produção/ASL - Referências Candidatas v1.6]]; todas as opções estão pendentes de decisão autoral.

## 2. Liberdade do Organizador

O ASL rege acabamento, letra e identidade editorial. Não fixa quantidade, geometria, enquadramento, perspectiva, ângulo, pose, composição cinematográfica, hierarquia ou ritmo. O Organizador escolhe esses elementos segundo a cena e mantém a faixa livre de **1 a 9 painéis narrativos**.

O Gerador conserva contagem, ordem, intenção e elenco do storyboard. Uma variação geométrica sem consequência material permanece aceitável conforme os módulos 13 e 17. O ASL não introduz grade padrão, proporções obrigatórias nem modelo de câmera.

## 3. VIL — verificação por personagem e painel

Para cada personagem e painel em que aparece, o manifesto declara os requisitos vigentes e a revisão registra esperado, observado, evidência, visibilidade e resultado para:

`FACE_IDENTITY`, `HAIR_COLOR`, `EYE_COLOR`, `SPECIES_TRAITS`, `OUTFIT_ACCESSORIES`, `PERMANENT_SCARS`, `TEMPORARY_INJURY`, `ANATOMICAL_LATERALITY`, `FORM_TRANSFORMATION` e `PHYSICAL_MAGICAL_STATE`.

Cada estado visual usa `PASS`, `FAIL`, `NOT_VERIFIABLE` ou `NOT_APPLICABLE`. O campo `visibility` distingue `VISIBLE`, `OCCLUDED`, `NOT_IN_FRAME`, `NOT_APPLICABLE` e `NOT_VERIFIABLE`.

Quando roupa, enquadramento ou oclusão impedem ver uma característica, registre o motivo e use `NOT_APPLICABLE` ou `NOT_VERIFIABLE`. Um requisito oculto não é uma falha visual. Uma característica visível divergente pode ser `FAIL`; uma lesão, cicatriz, forma ou lateralidade só é classificada contra fonte vigente e estado narrativo confirmado. Para lateralidade, registre lado anatômico separado do lado da imagem.

Elenco é conferido por painel contra `expected_cast_ids`. Um personagem globalmente listado não está automaticamente presente em todos os painéis. Personagem extra ou ausente é anotado com evidência visual; falha de elenco bloqueia quando contradiz o storyboard.

O `braincheck.py` valida a completude e coerência dos registros. Ele não interpreta pixels nem decide se uma característica está visível; essa decisão exige inspeção humana da imagem.

## 4. Três estados de prontidão

O comando `validate` informa separadamente:

1. **`STRUCTURAL_READY`** — esquema, campos, hash de texto, perfis, elenco por painel, contagem, ordem, vínculos e campos de revisão são coerentes.
2. **`OPERATIONAL_READY`** — ASL aprovado, referências essenciais disponíveis e preparadas, com rota comprovada para a ferramenta, modo e sessão atuais. Rota ausente, indisponível ou desconhecida bloqueia este estado.
3. **`PAGE_READY`** — os dois estados anteriores estão prontos e a autorização do autor cobre explicitamente a página.

Uma página pode estar estruturalmente pronta e operacionalmente bloqueada. `PAGE_READY` autoriza a chamada dentro do escopo; não aprova a imagem.

Antes da chamada, referências ficam registradas como preparadas. A rota comprovada permite avaliar sua entrega potencial. Na chamada, registre separadamente se foram anexadas e transmitidas. Depois, registre aceitação ou rejeição pela ferramenta somente com evidência; quando a ferramenta não fornece confirmação, mantenha `UNKNOWN` ou `NOT_REPORTED`. Uma página ainda pode estar operacionalmente pronta antes da chamada sem recibo futuro de aceitação.

Se uma chamada for registrada como transmitida, cada referência essencial selecionada deve constar como anexada e transmitida. Referência preparada que faltou na chamada bloqueia a validação operacional daquela execução.

## 5. Rotas, hashes e limite de referências

Registre ferramenta, modo, versão/sessão quando disponível, identificador da rota e evidência datada da capacidade de anexar referências. `SUPPORTED` requer evidência identificável. `UNKNOWN` e `UNSUPPORTED` bloqueiam `OPERATIONAL_READY` quando referências essenciais são necessárias.

Inclua no fingerprint o pedido preparado, o texto efetivamente transmitido, seu SHA-256, IDs e estados de referências anexadas/transmitidas e os hashes dos arquivos. Alterar qualquer entrada depois da validação exige novo fingerprint. Não fabrique recibos nem reconstrua anexos não registrados.

`reference_limit` é dado contextual. A observação provisória de cinco referências de uma chamada específica não é limite universal do modelo. Registre limite apenas quando documentado para a ferramenta e modo em uso; sem evidência, deixe-o nulo e descreva a rota comprovada.

## 6. Texto, emojis e leitura RTL

Cada item imprimível liga ID, painel, categoria, locutor quando houver, texto-fonte e superfície visível. Converta marcadores Markdown de formatação para estilo tipográfico e preserve as palavras, acentos, emojis, pontuação e idioma. A superfície visível deve corresponder ao texto-fonte após a conversão declarada. Nota editorial não vira fala, legenda nem SFX.

O pedido transmitido precisa preservar literalmente o pedido preparado e cada item textual. A revisão visual confere grafia, locutor, balão, cauda, glifos, pontuação e legibilidade. A ordem declarada de painéis deve coincidir com a ordem aprovada do storyboard, incluindo leitura RTL. O Gerador não reescreve diálogo.

## 7. Revisão e aprovação

Use estados independentes para:

- **revisão técnica** — validação do pacote e dos requisitos estruturais;
- **revisão artística** — inspeção visual da candidata contra ASL, VIL e storyboard;
- **aprovação autoral** — decisão explícita do autor.

Não derive aprovação artística ou autoral de `PAGE_READY`, de `review` sem inspeção ou de checkpoint técnico. Registre a candidata e seu hash. Não promova arquivo rejeitado a final ou referência canônica. Mantenha o limite v1.5 de três gerações por página e a proibição de regeneração somente por geometria aceitável.

## 8. Compatibilidade histórica

Manifestos v1.4 e v1.5 podem ser validados em modo explícito de compatibilidade para leitura e auditoria. A saída identifica `VALIDADO_HISTORICO`, marca `PAGE_READY` falso e não libera produção. Não migre ou sobrescreva os pacotes históricos automaticamente.
