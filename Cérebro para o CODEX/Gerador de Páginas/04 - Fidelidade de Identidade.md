---
id: protocolo-04-fidelidade-de-identidade
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Fidelidade de Identidade

Use IDs únicos e fontes atuais. Compare rosto, espécie, corpo, cabelo/olhos, orelhas/cauda/chifres, marcas/cicatrizes, forma, silhueta e escala. Preserve diferenças entre personagens homônimos, versões, estados e figurinos. Por exemplo, Kael rival e Kael Vorran são pessoas diferentes; não use arte/nome abreviado sem ID.

Reforce traços que distinguem o personagem em cada bloco do prompt onde possa haver troca. Não use descrição genérica como substituto de referência. Traço ausente ou desconhecido permanece desconhecido. Não adicione acessório, roupa, habilidade ou aura com base em fandom. Se imagem não permite identificar um elemento, marque não verificado.

## Versão 1.1 — Identidade bloqueada
Para cada ID, compare somente características confirmadas: raça/espécie, idade aparente, proporções/corpo, altura relativa, pele, face, olhos, cabelo, orelhas, cauda, chifres, marcas, cicatrizes, silhueta e forma. Separe traços invariáveis, dependentes de forma, temporários, desconhecidos e proibidos. Não invente o ausente nem transfira atributo entre personagens.

Associe explicitamente descrição, personagem, figurino e referência. Em painéis de risco de confusão, reforce apenas os traços distintivos visíveis. Arte gerada anterior não substitui fonte canônica. Se enquadramento/qualidade não permite verificar um requisito, registre NÃO VERIFICÁVEL.

## Versão 1.2 — Perfil ativo e retorno
Antes de comparar a candidata, recupere o perfil visual ativo do manifesto e compare-o às fontes associadas. Valide identidade permanente e aparência vigente separadamente. Para cabelo, confira cor, comprimento, estrutura, franja/divisão, preso/solto, tranças e acessórios; movimento natural por vento, gravidade, combate ou umidade não autoriza nova estrutura. Ao retornar após ausência, aplique o último estado válido e não escolha uma versão antiga. Sem evidência suficiente, marque NÃO VERIFICÁVEL.

## VIV por painel v1.4
Compare cada pessoa com perfil e âncoras discriminativas vinculados às fontes; registre esperado/observado/evidência/gravidade/resultado. Câmera e iluminação podem ocultar traços sem mudá-los. Os metadados do gate não substituem julgamento visual. Ver [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Matriz VIL v1.6
Revise separadamente rosto, cor de cabelo, cor dos olhos, traços de espécie, roupa/acessórios, cicatrizes permanentes, ferimentos temporários, lateralidade anatômica, forma/transformação e estado físico/mágico. Para cada requisito indique visibilidade, esperado, observado, evidência e resultado. Traço encoberto pelo enquadramento/roupa recebe justificativa `NOT_APPLICABLE` ou `NOT_VERIFIABLE`; não classifique falta de evidência como discrepância. Uma falha visível se compara à fonte canônica e ao estado da página.
