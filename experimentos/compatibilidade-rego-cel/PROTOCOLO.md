# P40 R2: equivalência de contratos entre políticas publicadas

Registro de 15/10/2026, antes de obter as revisões atuais e executar políticas. O estudo anterior conhece o defeito de porta de registry. Esta extensão não é descoberta cega, nova reserva histórica ou estimativa de sensibilidade. A hipótese exploratória é que equivalência por propósito publicado precisa ser verificada por entradas e escopos, mesmo entre implementações diferentes.

## Seleção e contrato

A tabela oficial de migração Gatekeeper–Kyverno relaciona `disallowedtags` e `Disallow Latest Tag`. Selecionar essas duas políticas, sem filtrar commits por bugs. Fixar HEAD por SHA e obter somente os arquivos e testes das políticas. Gatekeeper com tags proibidas `latest` e exceções vazias. Kyverno com a política publicada, sem mudar sua lógica. Usar executores nativos Gator e Kyverno CLI, fixando versões e hashes. OPA isolado é controle adicional da política Gatekeeper, não implementação independente.

Contrato comum prescrito: em um Pod, qualquer imagem sem tag explícita ou com tag exatamente `latest` produz violação. Tags `stable` e `LATEST` são permitidas. Examinar separadamente `containers`, `initContainers` e `ephemeralContainers`. Para posições auxiliares, incluir container principal com imagem `registry.example/anchor:stable`. Não puxar imagens, criar Pods ou tocar em cluster. Não afirmar validade de admissão ao testar uma seção ephemeralContainers em objeto estático.

## Grade e oráculo

Grade completa, definida antes da leitura da implementação atual: 4 prefixos (`''`, `registry.example/`, `registry.example:5000/`, `[2001:db8::1]:5000/`) × 2 caminhos (`app`, `team/app`) × 4 tags (ausente, `stable`, `latest`, `LATEST`) × 3 posições = 96 objetos. Chave de oráculo provém dos componentes da construção, nunca de saída da política. Conferir a validade sintática das 32 imagens com o parser oficial `distribution/reference` antes da campanha. Sintaxe rejeitada é inelegível e será registrada, sem substituir a entrada. Digest, wildcard, referência malformada e host impostor estão fora do domínio.

Relações prescritas: variar prefixo mantendo tag/caminho/posição, variar caminho mantendo prefixo/tag/posição, mover imagem entre posições mantendo uma âncora permitida. Essas relações só devem ser julgadas conforme o escopo declarado da política. Divergência de escopo publicado não é bug de motor. Publicar também conformidade com o contrato comum, distinguindo incompatibilidade de migração e violação da especificação do fornecedor.

## Execução e interpretação

Qualificar instalação e formatos com três casos separados: tag stable, latest e ausente, sempre no container principal, prefixo registry.example/. Congelar entradas e comandos antes da campanha. Executar todos os 96 objetos por cada um dos três caminhos, sem substituir erro por decisão. Registrar stdout/stderr, código de saída, tempo monotônico, contagens e mensagens. Rodar uma vez por objeto/pipeline, pois se avalia decisão determinística, sem estimar desempenho populacional. Custos são tempos de processo e número de invocações, não latência do motor ou webhook. Executar também os testes nativos disponíveis nas revisões selecionadas, registrando indisponibilidade ou diferenças de escopo.

Não adaptar entradas ou expectativas a resultados. Uma correção necessária de instrumentação terá emenda e tentativas anteriores preservadas. Explicar sinais por família de representação, não chamar 96 entradas de 96 defeitos. Publicar desacordos, concordâncias incorretas, erros e incompatibilidades sem amalgamar os casos históricos. Após resultados, é permitido inspecionar a implementação para explicar mecanismos. Não executar instalação Kubernetes ou benchmark de carga.
