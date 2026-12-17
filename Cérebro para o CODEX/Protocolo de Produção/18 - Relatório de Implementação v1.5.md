---
id: protocolo-18-relatorio-implementacao-v15
tipo: protocolo-producao
agente: compartilhado
status: REGISTRO
versao: 1.5
compatibilidade_operacional: 1.5
revisado_em: 2026-12-16
tags: [producao-manga, auditoria, protocolo, v1.5]
---

# Relatório de Implementação — Protocolo Oficial v1.5

## Resumo de execução

A v1.5 foi implementada no Cérebro como correção operacional sistêmica. O critério anterior tratava a geometria planejada como uma tolerância matemática: diferenças de altura, largura e percentual eram registradas como falhas `MAJOR`, mesmo sem dano à leitura ou à narrativa. A política, as entradas do Organizador e do Gerador, os modelos de manifesto e `braincheck.py` agora distinguem estrutura e conteúdo de variações compositivas.

As proteções de identidade canônica, presença/elenco, figurino, estados, continuidade e quantidade/ordem de painéis permanecem rigorosas. Geometria e acabamento só bloqueiam quando há uma consequência material observável. O fluxo limita a três imagens por página, com duas tentativas adicionais justificadas apenas por erro crítico ou grave material.

Não foram geradas imagens nesta implementação. Páginas, storyboards, manifestos-fonte do Capítulo 12 e candidatas históricas foram preservados. Não houve commit nem push.

## Causa raiz

O resultado de P029 decorreu de instruções contraditórias e critérios de revisão do próprio Cérebro; o Gerador seguiu o procedimento vigente na ocasião.

1. A execução herdou do ciclo v1.3 instruções que pediam execução literal da planta, coordenadas e percentuais. O texto preparado de P029 acrescentou várias correções com “exatamente”, proibição de mover limites e um mapa numérico explícito (P01 19,2%, P02 14,6%, P03 20% e bloco inferior 43,8%). Isso elevou uma referência compositiva a requisito de aprovação.
2. O VIV do manifesto v1.4 registrou cada diferença geométrica como `FAIL`/`MAJOR`, sem campo para demonstrar se o efeito era material. O registro editorial e a contagem correta não neutralizavam essas falhas no conjunto.
3. O fluxo de correção repetiu a exigência de precisão de layout nas instruções seguintes. Sem uma regra que proíba regenerar exclusivamente por geometria e sem limite operacional explícito, três rejeições geométricas levaram a uma quarta imagem.
4. O schema v1.4 não tinha um `page_review` separado para ordem, narrativa, diálogo, continuidade e geometria com `impact_material`. Assim, conformidade narrativa/estrutural e conformidade numérica ficaram misturadas.

A correção abrangeu as instruções dos dois papéis, a autoridade compartilhada de aprovação, os modelos e o validador. Os registros históricos continuam intactos e são interpretados em rota de compatibilidade, sem reescrita.

## Critérios de aprovação

| Área | Regra anterior observada em P029 | Regra v1.5 |
|---|---|---|
| Identidade e cânone | Checagem VIV por personagem, mas concorria com a geometria sem prioridade clara | Erros reais de identidade/cânone são críticos e bloqueiam; continuam exigindo inspeção visual por personagem e painel |
| Quantidade de painéis | Contagem presente, junto de medidas exatas no mesmo critério | A contagem aprovada é exata; painel extra, faltante, fundido ou subdividido bloqueia |
| Narrativa e texto | Verificados, mas não bastavam para superar `FAIL` geométrico | Falhas de ação, evento, diálogo, atribuição, leitura ou continuidade bloqueiam quando seu impacto é material |
| Geometria | Coordenadas e percentuais tratados como meta matemática; diferenças classificadas `MAJOR` | Coordenadas e percentuais são referências compositivas; diferenças sem impacto material são aceitas e informativas |
| Novas imagens | Sem limite preventivo que impedisse a repetição geométrica | Uma imagem inicial e até duas adicionais, cada uma justificada por falha crítica/grave material; parar após três imagens |
| Revisão visual | Registro centrado em falha por elemento, sem materialidade da página | `page_review` registra ordem, narrativa, legibilidade, continuidade e geometria, com evidência e `impact_material` |

## Documentação e modelos atualizados

As entradas, módulos e referências cruzadas foram harmonizados em `AGENTS.md`, Organizador, Gerador e Protocolo de Produção. Entre os módulos operacionais revisados estão:

- **Organizador:** entradas e fluxo de trabalho; paginação e ritmo; geometria/composição; direção artística/câmera; identidade/figurino; posicionamento/continuidade; poderes/transformações; modelo de storyboard; validação; exemplos de composição.
- **Gerador:** entradas e fluxo; recebimento do storyboard; seleção de referências; identidade; figurinos/equipamentos; continuidade; execução compositiva; magias/transformações; construção do prompt; identidade gráfica; validação painel a painel; critérios de rejeição; correções/regeneração; salvamento; limitações e métodos alternativos.
- **Protocolo:** índice, responsabilidades, hierarquia, referências, comunicação, continuidade, numeração, identidade gráfica, inconsistências, glossário/contagem, versões, modelo de manifesto, regressões, direção artística, identidade/confiabilidade e a nova política de aprovação/economia.

Foram acrescentados ou atualizados:

- [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]] — autoridade v1.5 para gravidade, revisão, liberdade compositiva e tentativas.
- `ferramentas/manifesto-pagina-v1.5.template.json` — inclui `image_generated`, justificativa para imagem adicional e `page_review`; preserva o template v1.4 como histórico.
- `ferramentas/braincheck.py` — validação, revisão, compatibilidade, sequência, histórico de tentativas e métricas v1.5.
- `ferramentas/test_braincheck.py` — regressões comportamentais executáveis.
- `evidencias/P029-CAND-04-review-v1.5.json` — parecer retrospectivo externo, ligado aos SHA-256 do manifesto de execução e da candidata.
- Este relatório, que registra o diagnóstico, as evidências e os limites de retomada.

A referência local de cinco caminhos de imagem recusada em uma chamada v1.4 foi mantida como observação contextual, não como limite universal. As notas de identidade continuam priorizando fontes canônicas e não exigem gabarito geométrico.

## Alterações no braincheck.py

- **`validate`:** aceita v1.4 somente quando solicitada a compatibilidade; conserva checagem documental, fingerprint, referências, estados, identidades registradas e contagem. A interpretação compatível não reescreve o manifesto-fonte.
- **`review`:** avalia `page_review`, contagem e falhas críticas/graves; permite registrar `GEOMETRY` como falha visual informativa com `impact_material: false`. A ferramenta valida os registros, não examina pixels nem comprova identidade automaticamente.
- **Revisão histórica:** o overlay deve apontar para a versão da política e corresponder ao hash do manifesto e da candidata, com evidência de inspeção. O resultado potencial retrospectivo não muda `REJECTED`, não concede aprovação e não promove a imagem a canônica. Agora a saída também expõe `generation_attempt` e `within_generation_policy`, com alerta quando a tentativa excede o limite vigente.
- **`sequence`:** continua consultando os arquivos numerados existentes e apontando lacunas/próxima página, sem escrever.
- **`metrics`:** separa imagem efetivamente observada de invocação técnica, resultado desconhecido, primeira aprovação, tentativas adicionais e regeneração exclusivamente geométrica. Uma recusa pré-imagem não é contada como imagem gerada sem evidência; créditos não confirmados permanecem desconhecidos.
- **Limite operacional:** o histórico de tentativas interrompe a página após três imagens sem aprovação; aprovação em uma tentativa impede nova geração posterior naquela página. O limite não aprova uma falha crítica/grave.

## Regressões e execução

Os testes T01–T25 foram preservados. T26–T45 implementam os cenários A–T do pedido (geometria sem materialidade, contagem, identidade, texto, leitura, continuidade, referências e interrupção). T46–T50 cobrem robustez de CLI, tipos, chamadas técnicas e sequência após aprovação. T51 verifica que uma revisão retrospectiva identifica uma quarta tentativa como fora do limite v1.5.

Execução real no diretório `Protocolo de Produção/ferramentas`:

```text
python -B -m unittest -v test_braincheck.py
Ran 51 tests — OK
```

Os fixtures são temporários; não acionam geração de imagem.

## Compatibilidade do Capítulo 12, páginas 029–032

Foram validados os quatro manifestos originais e as quatro cópias externas de execução com `--compat-v1.4`. Todos retornaram `PRONTO`, sem bloqueadores. Os itens `NÃO VERIFICÁVEIS` restantes são limitações declaradas de capacidade/gate e não erros estruturais. A validação não muda hashes.

| Página | SHA-256 manifesto original | SHA-256 cópia de execução |
|---|---|---|
| 029 | `205B548C72024620AC7B695A3D0A0EDF4F9333B994B6FEA53B4AD708A25024B0` | `4EBAD3170EDAACB1C7F4D5B7F382DD0AB3E7D694E7C713FA42A19BE6D7364E4C` |
| 030 | `F2F40B5B07E6E819CE82716EBDBCC682624DA12B40200CC7FC0C7A6B0B94CB00` | `D4FFBD8F022F95929DD65C12F3EC1BFFC526F4B7D32138799D2148280771EEE3` |
| 031 | `F33B306DCB3C93B85978FD5AC9F2275D3DD5B34B0D7CE432CC96228B8A5C3882` | `EC36F13834144FE7F641323DFA9FBE4F52A13C0CA6EBB14ECAD34E1C1AB1D1C5` |
| 032 | `37D32423FA4323EE2CAFDC8A1658443993A96768F0D0AFAE19B39CB1163D01DE` | `7EFD492E2405240302353BB713374026EFDADD2EB3120A9CA95FB867382B4EFA` |

Os originais ficam em `_storyboard-P029-P032-v1.4`; as cópias auditáveis ficam em `_execucao-P029-P032-v1.4-20261216`. Esta compatibilidade não exige uma nova organização narrativa apenas para aplicar critérios de aprovação atualizados.

## Análise da página 029

A inspeção compara cada arquivo rastreado com seu próprio registro; `NOT_VERIFIABLE` não foi tratado como `PASS`.

| Candidata rastreada | Evidência determinante | Resultado retrospectivo v1.5 |
|---|---|---|
| CAND-01, geração 1 | Círculo mágico ainda aparece em P02; Miku não mostra as orelhas baixas solicitadas em P04. | Não potencial: conserva divergências de estado/ação, além das diferenças geométricas. |
| CAND-02, geração 2 | Círculo apagado em P02, mas a mão continua levantada junto ao rosto. O arquivo também tem 1113×1413; essa diferença de proporção, isoladamente, não é motivo de rejeição v1.5. | Não potencial: a ação de baixar a mão, explicitada no storyboard, não está concluída/visível. O registro histórico confirma que não foi rejeitada só pela geometria. |
| CAND-03, geração 3 | Cinco painéis e sequência presentes; o círculo se apaga, mas o enquadramento corta as mãos de Riley, então a ação de baixá-la não é verificável. | Não potencial para aprovação: requisito essencial de ação permanece não verificável. A geometria isolada seria tolerável. |
| CAND-04, geração 4 | Cinco quadros e ordem preservados; identidades, figurinos, textos e estados registrados como conformes; mão de Riley visivelmente abaixo do rosto em P02; nenhuma consequência material da geometria observada. | **Primeira candidata potencialmente aprovável entre as quatro gerações registradas.** O overlay v1.5 retorna `POTENCIALMENTE APROVÁVEL`, zero bloqueadores e `approval_granted: false`. Histórico segue `REJECTED`. |

A narrativa informativa do pedido dizia que a candidata 2 preservava todos os estados; a leitura do arquivo e do VIV registrado mostram que a mão de Riley ainda estava junto ao rosto. A candidata 3 também não permite confirmar a mão, pois está cortada. Portanto, a candidata 4 é a primeira em que o estado completo aparece e pode ser avaliado como conforme sem punir a geometria.

A candidata 4 tem SHA-256 `BF3F5CF8A7AD7707635229E42F2D301E7CB83964D5FA8D1A8B8A4FA3774BB97E`; o overlay corresponde ao manifesto externo de execução e à imagem. **Ela foi a quarta imagem do histórico**, além do limite padrão de três da v1.5. A revisão retrospectiva agora informa `generation_attempt: 4` e `within_generation_policy: false`. O fato de a arte poder atender à revisão v1.5 não regulariza o excesso nem altera seu status. Num fluxo v1.5, a produção teria parado depois da candidata 3 e apresentado o requisito ainda não verificável ao autor, sem iniciar a 4ª imagem.

Também existem `029-tentativa-05-layout-composta.png` e `029-tentativa-06-layout-composta.png` na pasta de candidatas. Ambas foram abertas e inspecionadas; visualmente mantêm cinco quadros e a cena, mas não aparecem como imagens geradas nem como candidatas no GTL/manifesto v1.4. Seus nomes, horários e aparências não comprovam método de criação, cadeia de revisão ou relação de tentativa. São artefatos posteriores e sem rastreio; não foram promovidos, registrados como geração adicional ou aprovados. Assim, a conclusão de “primeira” refere-se às quatro imagens de geração efetivamente registradas, e não atribui proveniência incerta aos dois layouts compostos.

## Como retomar

1. Manter P029 pendente até decisão autoral sobre o destino da candidata potencial. O overlay é somente uma avaliação técnica retrospectiva; a candidata não está canônica nem aprovada para publicação.
2. Continuar a validação documental v1.4 via cópias externas, por exemplo:

```powershell
python braincheck.py validate <caminho>\_execucao-P029-P032-v1.4-20261216\029.manifest.json --compat-v1.4
python braincheck.py validate <caminho>\_execucao-P029-P032-v1.4-20261216\030.manifest.json --compat-v1.4
python braincheck.py validate <caminho>\_execucao-P029-P032-v1.4-20261216\031.manifest.json --compat-v1.4
python braincheck.py validate <caminho>\_execucao-P029-P032-v1.4-20261216\032.manifest.json --compat-v1.4
```

3. Reabrir a revisão retrospectiva P029, se necessário, com o overlay externo e ambos os fingerprints. Para produção futura, criar manifesto v1.5 a partir do template novo e inspecionar identidade, contagem, leitura, narrativa, texto e continuidade antes de aprovar.
4. Não usar a geometria isolada para pedir outra imagem. Se surgir erro crítico/grave material, registrar impacto, causa e mudança concreta; após a terceira imagem sem aprovação, parar e apresentar o bloqueio.

## Limitações e riscos restantes

- `braincheck.py` não vê pixels: VIV e `page_review` dependem de inspeção humana do arquivo real, ligada a fingerprint/evidência.
- O ambiente não demonstrou um gate técnico capaz de impedir chamadas de geração. O limite de tentativas é aplicado pelo procedimento e pelo validador sobre registros disponíveis.
- A recusa de uma chamada com mais de cinco caminhos foi observada em um caso específico. Não é possível generalizá-la sem nova evidência.
- CAND-05/06 carecem de GTL e proveniência rastreável. Não há base para inferir se consumiram chamadas/créditos; por isso foram excluídas das métricas de geração.
- Créditos, chamadas recusadas e custos desconhecidos não são estimados. Métricas só são tão completas quanto os registros.
- A classificação de impacto material ainda requer julgamento editorial. O requisito é registrar consequência concreta, evitando tanto falsos bloqueios geométricos quanto a flexibilização de identidade/estrutura.

## Integridade e escopo

Os quatro manifestos originais e as quatro cópias de execução mantêm os SHA-256 da tabela. Storyboard, imagens existentes, histórico de candidatas e fichas canônicas não foram sobrescritos. A auditoria retrospectiva foi gravada fora dos manifestos. As proteções de identidade visual v1.4, perfis visuais ativos, referências por personagem/finalidade, âncoras, estados/figurinos, fingerprints, preflight e inspeção por personagem/painel permanecem vigentes. O intervalo livre de 1–9 painéis também permanece; não foi introduzida uma contagem preferida.
