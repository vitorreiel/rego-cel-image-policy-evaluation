# Compatibilidade entre políticas Rego e CEL para validar imagens Kubernetes

Este artefato acompanha a avaliação de políticas de validação de imagens sob um contrato comum. Ele preserva resultados agregados e acrescenta os scripts, entradas e protocolos necessários para repetir a avaliação Rego/CEL em ambiente local. A análise não representa teste de admissão em cluster.

## Estrutura

- `decisoes-agregadas.json`: contagens por contexto.
- `adaptacao-e-transferencia.json`: avaliação de adaptação e objetos adicionais.
- `reserva-e-contraste-focal.json`: reserva histórica e contraste entre revisões.
- [`experimentos/compatibilidade-rego-cel/README.md`](experimentos/compatibilidade-rego-cel/README.md): diretório com protocolos, políticas, fixtures, executores e analisadores da avaliação Rego/CEL.
- `SHA256SUMS`: hashes dos resultados agregados e do pacote.

## Selos considerados

Disponíveis e Funcionais para reanálise offline. Não reivindicamos Experimentos Reprodutíveis sem instalação limpa e avaliação independente em outra máquina. A repetição depende de versões externas explicitadas no protocolo.

## Informações básicas e dependências

A campanha é local e opera sobre objetos de teste, sem cluster Kubernetes, registry, nuvem ou GPU. A reanálise requer Python 3.10 ou superior e biblioteca padrão. A reprodução requer OPA 1.21.1, Gator 3.23.1, Kyverno CLI 1.19.1 e o parser Go identificado no README interno. Os binários não são redistribuídos; obtenha-os de suas fontes oficiais e confira os hashes descritos no pacote.

## Segurança

Os scripts avaliam políticas em fixtures locais e gravam em diretórios novos. Não aponte os comandos para cluster, registry ou dados de produção e revise as versões dos binários antes de executar. Não há credenciais necessárias. Caminhos absolutos da estação de desenvolvimento foram removidos dos metadados de execução para permitir portabilidade; decisões e resultados foram mantidos.

## Instalação

Confira os hashes em [`experimentos/compatibilidade-rego-cel/SHA256SUMS`](experimentos/compatibilidade-rego-cel/SHA256SUMS) e siga o README do diretório [`experimentos/compatibilidade-rego-cel/README.md`](experimentos/compatibilidade-rego-cel/README.md). Os arquivos ficam disponíveis diretamente no repositório. Para conferir também os arquivos agregados na raiz:

```sh
shasum -a 256 -c SHA256SUMS
```

No Linux, `sha256sum -c SHA256SUMS` substitui `shasum`.

## Teste mínimo

Na pasta `experimentos/compatibilidade-rego-cel/`, confira a sintaxe dos executores:

```sh
python3 -m py_compile executar.py executar_reparo.py analisar.py analisar_reparo.py
```

Esse comando verifica a sintaxe sem executar as ferramentas. As instruções para executar e analisar novas campanhas estão no README do diretório.

## Experimentos

Os scripts `executar.py` e `executar_reparo.py` repetem as grades sobre entradas fixadas e escrevem saídas em diretórios novos. Siga as versões e os comandos do README interno; compare resultados por identificador e mantenha execuções novas separadas das arquivadas. O estudo cobre uma família de políticas e não mede prevalência de incompatibilidades nem desempenho de admissão.

## Licença

Os resultados agregados da raiz seguem CC BY 4.0. O código e a documentação próprios do pacote incluem aviso MIT. As fontes de políticas e testes preservam as licenças originais fornecidas junto a cada componente.
