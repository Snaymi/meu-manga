---
id: protocolo-04-contrato-de-comunicacao
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.4
compatibilidade_operacional: 1.5
revisado_em: 2026-12-16
tags: [producao-manga, protocolo, protocolo]
---

# Contrato de Comunicação Organizador ↔ Gerador

Use [[Organizador de Páginas/17 - Modelo Oficial de Storyboard]] e [[Protocolo de Produção/11 - Modelo de Manifesto de Referências, Estados e Validação]]. A entrega contém: temporada/capítulo/página/versão/estado; objetivo e intervalo literal de roteiro; proporção, leitura, perfil visual e página anterior; elenco e IDs, roupa/forma/objetos, fontes/limites; ambiente/luz/mapa/estado inicial; contagem exata, ordem, geometria/área de fala por painel; câmera, profundidade, ação, expressão, olhar, efeitos e falas/SFX literais com IDs; delta e estado final; validação.

O Gerador confirma recebimento e aponta lacunas antes de gerar. “Aprovado para execução” significa storyboard legível e suficiente, não licença para alterar história. Retorna candidata, manifesto, contagem observada, validação por painel, falhas/limitações e destino proposto. Só o autor aprova exceção narrativa. Associe cada imagem ao personagem/local e ao propósito; não descarte referência essencial sem registrar motivo.

## Versão 1.1 — Estados e campos obrigatórios
Estados do storyboard: RASCUNHO, EM VALIDAÇÃO, VALIDADO TECNICAMENTE, AUTORIZADO PARA GERAÇÃO ou BLOQUEADO POR INCONSISTÊNCIA. Estados da página: CANDIDATA, EM VALIDAÇÃO, REJEITADA, VALIDADA TECNICAMENTE, VALIDADA COM RESSALVAS LEVES ou APROVADA PELO AUTOR (somente com aprovação explícita).

Pedido direto do autor para gerar páginas/lote concede AUTORIZADO PARA GERAÇÃO dentro do escopo pedido, mesmo que a versão apresentada antes fosse rascunho. O Gerador registra a solicitação, confirma a versão/fonte, valida requisitos e segue autonomamente no lote. Não pede autorização repetida por página. Se houver contradição essencial, bloqueia somente o trecho dependente. Autorização de geração nunca significa aprovação da imagem.

Handoff acrescenta: ID e metadados da fonte narrativa; IDs de eventos/falas/SFX e seus trechos; autorização e escopo; mapa de leitura e núcleo/módulos consultados; ledger de personagem/figurino/estado; lado anatômico e posição; restrições globais/locais; resultado por requisito/painel; prompt efetivamente enviado e referências realmente enviadas, quando registrados. Requisito essencial não verificado não recebe “conforme”.

## Versão 1.2 — Handoff de estado visual e composição
O pacote inclui manifesto visual operacional externo e autocontido. Por personagem, registre ID inequívoco; identidade permanente; ID do perfil vigente; figurino e penteado; forma; acessórios, armas e equipamentos; condições e danos; fontes/caminhos; origem da definição; validade narrativa; último estado válido; mudanças autorizadas e elementos que permanecem. Inclua personagens que continuam no ambiente ou podem retornar mesmo fora de quadro ou temporariamente ausentes.

O storyboard registra por página intenção de cena/emocional, objetivo narrativo, acontecimento de maior destaque, quantidade exata escolhida (1–9), breve justificativa artística, geometria de referência, leitura, relação com páginas vizinhas e estados de entrada/saída. O Gerador confirma perfil e referências, executa exatamente a contagem e a ordem e valida por personagem, requisito e painel. Geometria e percentuais orientam a composição, sem exigência de reprodução matemática. Mudança de roupa ou penteado só vale após a transição indicada pelo roteiro ou pelo autor; sem transição, o estado anterior persiste. A contagem deve estar entre 1 e 9; qualquer exceção fora do intervalo exige autorização explícita do autor.

## Versão 1.3 — Direção visual no handoff
Acrescente ao handoff intenção/emoção, atmosfera, foco, acontecimento principal, ritmo, hierarquia/painel dominante, tipo de composição, leitura, relação com as últimas cinco páginas e função de eventual repetição. O Organizador entrega contagem e ordem exatas, geometria de referência e áreas legíveis para texto. O Gerador mantém contagem, ordem e conteúdo, incluindo splash page de um painel; adaptações geométricas são aceitáveis sem impacto material. Direção completa: [[Protocolo de Produção/13 - Direção Artística, Ritmo e Composição Narrativa]] e [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]].

## v1.4 — Resultado do gate e evidência
Antes de gerar, o Gerador registra o resultado do PGG e seu fingerprint no GTL. PRONTO libera operacionalmente a página; BLOQUEADO impede a chamada da ferramenta para ela. Limite ou recibo não exposto é NÃO VERIFICÁVEL, sem recibo inventado. A implementação e seus limites estão em [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].
