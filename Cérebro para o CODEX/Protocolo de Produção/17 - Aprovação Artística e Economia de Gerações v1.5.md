---
id: protocolo-aprovacao-artistica-e-economia-v15
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, aprovacao, identidade-visual, eficiencia]
---

# Aprovação Artística e Economia de Gerações — base v1.5, aplicação v1.6

Esta nota define gravidade, liberdade compositiva e novas tentativas. Para ASL, VIL ampliada, estados de prontidão e evidência de referência, aplique [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. Mantenha revisão técnica, revisão artística e aprovação autoral separadas. Para os demais mecanismos de identidade e confiabilidade, consulte [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]]. A aprovação de composição permanece subordinada à intenção narrativa e à liberdade geométrica.

## 1. Ordem de prioridade

1. **Identidade e cânone:** personagem, traços, espécie, forma, figurino, acessórios, estados e presença corretos. Um erro real de identidade/cânone bloqueia.
2. **Estrutura:** exatamente a quantidade de painéis narrativos definida pelo Organizador, sem fundir, subdividir, omitir ou acrescentar painel.
3. **Narrativa e leitura:** acontecimentos, diálogos, locutores, continuidade, ordem de leitura e legibilidade preservados.
4. **Composição artística:** geometria, proporções, enquadramento, posição, iluminação e acabamento servem à narrativa, mas podem variar sem consequência material.

Manter contagem e conteúdo exatos não significa exigir coordenadas, dimensões ou percentuais exatos. O storyboard protege o cânone e a intenção narrativa; seus mapas geométricos orientam a composição.

## 2. Gravidade e decisão

### Crítico — bloquear

Bloqueie troca, mistura ou irreconhecibilidade de personagens; espécie, traços, figurino, forma, anatomia, equipamento ou estado canônico incorretos; presença/ausência indevida; quantidade incorreta de painéis; painel narrativo obrigatório fundido, omitido ou subdividido; contradição direta com o cânone. Não reduza a gravidade de erro de identidade por causa de uma boa composição ou de um limite de tentativas.

### Grave — bloquear somente com impacto material

São falhas de fala, locutor, acontecimento, ação, ordem, legibilidade, continuidade espacial, expressão essencial, poder/efeito ou anatomia que mudem de modo relevante o que o leitor entende. Registre o efeito observável que torna a falha material. Uma divergência sem consequência material não justifica rejeição ou nova geração.

### Variação artística — aceitar

Aceite diferenças de altura/largura dos quadros, proporções, percentuais, redistribuição moderada de espaço, posição das divisórias, espessura das bordas, enquadramento, pose, posição relativa, perspectiva, iluminação, ambiente, partículas, sombras, efeitos decorativos e posição de balões quando identidade, intenção, conteúdo, atribuição, leitura e legibilidade permanecem preservados.

Variações aceitáveis são informativas. Não reprovam a candidata, não exigem correção posterior e não justificam regeneração. A soma de várias variações toleráveis não cria, por si só, um erro material.

## 3. Planta do Organizador

O Organizador define quantidade (livremente de 1 a 9), ordem, ritmo, hierarquia, função, enquadramento e uma geometria de referência. Coordenadas e percentuais são guias compositivos; não há tolerância percentual fixa nem meta matemática de reprodução.

O Gerador tenta seguir a planta na primeira composição. A revisão compara o resultado com a intenção, não cobra correspondência numérica. Uma diferença geométrica só bloqueia quando uma consequência essencial for demonstrada, como painel em falta/excesso, fala ou ação cortada, ordem confusa, texto ilegível ou acontecimento significativamente incompreensível. Registre e rejeite pela consequência (por exemplo, “o clímax foi cortado”), nunca apenas pelo percentual ou pelo tamanho medido.

Não estabeleça outro limite percentual em substituição ao antigo. Não exija gabarito visual, correção posterior ou nova candidata apenas para igualar a planta.

## 4. Revisão depois de cada geração

Inspecione visualmente a candidata real. Registre a imagem/fingerprint que foi vista e verifique, nesta ordem: identidade e elenco por painel; número exato de painéis; continuidade e estados; acontecimentos e ações; ordem; diálogos, atribuição e leitura; legibilidade; variações de composição. `braincheck.py` valida a estrutura e a consistência dos registros; não vê nem reconhece pixels. Um `PASS` preenchido sem inspeção real não é evidência.

O `page_review` registra `candidate_id`, `panel_count_expected`, `panel_count_observed` e verificações com `category`, `expected`, `observed`, `evidence`, `severity`, `result` e `impact_material`. As verificações mínimas são `READING_ORDER`, `NARRATIVE`, `DIALOGUE_LEGIBILITY` e `CONTINUITY`. Registre geometria em campo separado; para `GEOMETRY` com `FAIL`, indique explicitamente se houve consequência material. `impact_material: false` permite aprovação se os demais requisitos estiverem atendidos. `NOT_VERIFIABLE` não é `PASS`.

O VIV continua cobrindo cada personagem visível em cada painel. Personagem fora de quadro, presente apenas por voz ou legitimamente oculto deve ser representado por sua condição correta, não contado como erro de identidade nem omitido do estado de continuidade.

## 5. Economia de gerações e interrupção

Meta operacional: uma candidata aprovada com uma geração. Após cada resultado, aprove imediatamente se não há erro crítico/grave material. É proibido gerar de novo somente por geometria, preferência estética, variação aceitável ou busca preventiva de uma candidata mais bonita.

Limite padrão: uma geração inicial e até duas gerações adicionais da imagem da página. Uma chamada recusada antes de retornar imagem é registrada como invocação/rejeição técnica, não como imagem gerada, se houver evidência disso. Não presuma custo zero ou consumo quando o resultado não informa créditos.

Cada nova geração adicional requer registro de: erro objetivo; categoria e gravidade `CRITICAL` ou `MAJOR`; impacto material verdadeiro; hipótese causal; mudança concreta; estratégia; elementos que precisam ser preservados; e resultado da inspeção anterior. Rejeite tentativas motivadas exclusivamente por geometria. Se a falha relevante persistir, não repita a mesma estratégia automaticamente.

Após três gerações sem aprovação, interrompa a página e apresente o bloqueio ao autor. Não solicite uma quarta imagem por iniciativa própria. Atingir o limite não aprova erro crítico nem autoriza salvar uma página como final.

## 6. Referências e limites observados

Em uma chamada v1.4 de P029, `referenced_image_paths` recusou mais de cinco caminhos antes de retornar imagem; o registro diz que as duas referências de estilo excederam as cinco de identidade e indica zero créditos para aquela recusa. É uma observação desta chamada, não uma garantia universal para toda ferramenta, modo ou parâmetro. Reconfirme limites no contexto real. A documentação consultada para `num_last_images_to_include` também indica máximo cinco imagens recentes; não se deve confundir esse parâmetro com um limite demonstrado para caminhos locais.

Priorize referências de identidade, forma e estado canônicos sobre referências de estilo/diagramação opcionais. Não retire uma referência identitária essencial para anexar um gabarito. Folhas consolidadas podem ajudar se cada identidade e fonte continuarem separáveis, legíveis e rastreáveis; elas não substituem fontes canônicas. Gabarito não é obrigatório.

## 7. Compatibilidade e comandos

Manifestos v1.4 são aceitos explicitamente sob interpretação v1.5, sem reescrever fonte, storyboard, contagem, hashes ou histórico:

```powershell
python braincheck.py validate caminho\029.manifest.json --compat-v1.4
python braincheck.py review caminho\029.manifest.json --compat-v1.4 --candidate-id T2-C12-P029-CAND-02 --review-overlay caminho\revisao-v1.5.json
```

A revisão histórica requer overlay externo ligado por SHA-256 ao manifesto e à candidata, com inspeção e `page_review`. O relatório inclui `generation_attempt` e `within_generation_policy`; assim, uma imagem pode ser visualmente potencial sem tornar regular uma geração além do limite v1.5. O resultado `POTENCIALMENTE APROVÁVEL` é apenas uma avaliação retrospectiva: não altera o estado histórico `REJECTED`, não aprova para publicação e não torna a candidata canônica. Preserve os originais e seus fingerprints. A sequência continua determinada pelos arquivos reais da rota.

O comando `metrics` separa gerações com imagem observada de invocações da ferramenta e chamadas com resultado de geração desconhecido. Rejeições anteriores à imagem não aumentam gerações sem evidência. As métricas reportam falhas/tentativas por identidade, contagem, narrativa e geometria exclusiva; a meta para a última é zero. Créditos desconhecidos continuam desconhecidos, e nenhuma cota diária é presumida.

## 8. Proteções mantidas

Esta revisão não reduz VIL, RBS, perfis visuais ativos, âncoras discriminativas, fontes, estados/figurinos/transformações, hashes, validação estrutural, fingerprint, bloqueio pré-geração, inspeção visual por personagem/painel, sequência, nem a liberdade de 1–9 painéis. O que deixa de ser requisito de aprovação é somente a reprodução matemática da geometria quando não há consequência material.
