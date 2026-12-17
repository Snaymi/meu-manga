---
id: protocolo-19-limitacoes-e-metodos-alternativos
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Limitações e Métodos Alternativos

Confirme capacidade atual da ferramenta antes de prometer proporção, resolução, múltiplas referências, texto, máscaras, sementes ou edição localizada. Registre a experiência que sustenta cada afirmação. Limites anteriores são observações, não garantias futuras.

Fluxos possíveis, sujeitos a suporte e autorização: página inteira em uma geração; página com referência geométrica; painéis/grupos separados e montagem externa. Compare fidelidade, risco de inconsistência e requisitos. Não instalar ferramenta ou editar configuração. Se texto renderizado for falho, composição tipográfica externa só quando autorizada e sempre mantendo literalidade. Se nenhum fluxo atende, relate bloqueio e peça decisão; não degrade roteiro ou identidade em silêncio.

## Versão 1.1 — Capacidade e evidência
Capacidades e limites são associados à ferramenta/sessão/data testada. Cinco referências permanece observação provisória, não limite universal. Mantenha separados: método comprovado, método proposto e método não testado. Nesta versão, não houve novo teste de máscaras, edição localizada, composição externa, geração em grupos, letreiramento separado ou referências geométricas visuais.

Compare conceitualmente fidelidade, consistência, chamadas e trabalho operacional, mas não apresente hipótese como capacidade existente. Não gerar testes fora do escopo; pedir decisão somente se falta de capacidade bloquear requisito essencial.

## Limitações documentadas v1.4
Não presuma limite de referências, recibo, controle localizado ou consumo de créditos se não expostos pela ferramenta. Diferencie capacidade não verificada de falha real. Sem gate técnico suportado, aplique PGG operacional e registre fingerprint/limites. Fonte: [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Rota e limites v1.6
Registre a capacidade para ferramenta, modo e sessão atuais, com fonte e data observadas. Um route `UNKNOWN` bloqueia prontidão operacional para referências essenciais. `reference_limit: null` não significa limite universal; não use a antiga observação de cinco caminhos como regra do modelo. Não afirme aceitação de imagens sem confirmação. Métodos alternativos continuam hipótese até autorização e teste em escopo próprio; esta implementação não testou nem iniciou geração.

## Rota nativa de referência demonstrada em P048 v1.7
O registro P048 documenta `image_gen.imagegen` em modo `edit-image`, P047 como imagem-base e quatro pranchas consolidadas de referência. As fontes foram preservadas e mapeadas a IDs, hashes e posições/dimensões nas pranchas; os hashes consolidados foram registrados. A chamada com nove caminhos foi rejeitada antes de gerar; a chamada com cinco caminhos foi aceita nessa sessão específica. Não transforme essa observação em teto universal nem fixe quantidade de pranchas. Volte a comprovar a capacidade por ferramenta/modo/sessão e confirme os anexos que foram realmente transmitidos/aceitos. Consulte [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]].

O rastro da P048 comprova que a PNG candidata existia no pacote local e que seu hash foi registrado; relata que a imagem retornada foi copiada como candidata, mas não identifica a operação ou canal de materialização. A API nativa atualmente documentada retorna `image_url` e `output_hint` opcional, sem contrato de caminho local de saída. Não infira que `image_url` cria arquivo local. Antes de cada lote real, o próprio agente deve confirmar um meio suportado nesta sessão para obter, gravar e decodificar a candidata localmente; não solicite transferência manual ao autor. Se esse meio não estiver disponível, não inicie geração destinada à publicação.
