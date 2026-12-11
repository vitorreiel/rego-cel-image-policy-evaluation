# Compatibilidade entre políticas Rego e CEL para validar imagens Kubernetes

Este diretório reúne os protocolos, entradas fixadas, políticas e scripts usados para avaliar uma regra comum de tags de imagens em Gatekeeper/Rego e Kyverno/CEL. Os resultados agregados estão na raiz do repositório. As execuções novas gravam registros completos em pastas fornecidas pelo usuário, sem sobrescrever resultados anteriores. O estudo não avalia admissão em cluster nem desempenho de produção.

## Estrutura

- `executar.py`, `executar_reparo.py`: executam a grade original e a adaptação local.
- `analisar.py`, `analisar_reparo.py`: reconstroem as decisões e estatísticas de um diretório de execução.
- `inputs.json`, `qualification.json`: casos fixados para a grade e sua qualificação.
- `fontes/`: políticas, templates e suítes de teste com licenças preservadas.
- `reparo/`: adaptação CEL local, entradas adicionais e hashes de congelamento.
- `parser/`: parser independente de referências de imagem e módulos Go fixados.
- `PROTOCOLO.md`, `PROTOCOLO_REPARO.md`, `EMENDA_01.md`: desenho, adaptação e limites.
- `manifest.json`, `PROVENIENCIA.json`, `SHA256SUMS`: integridade e versões do material.

## Selos considerados

Disponível e Funcional para reexecução local das grades descritas. Não reivindicamos Experimentos Reprodutíveis verificados independentemente em instalação limpa.

## Informações básicas e dependências

A execução opera sobre objetos locais e não requer cluster Kubernetes, registry, credenciais, GPU ou nuvem. Requer Python 3.10+, Go 1.27.2, OPA 1.21.1, Gator 3.23.1 e Kyverno CLI 1.19.1. O parser é construído do código em `parser/`; os binários e distribuições não são redistribuídos. A coleta original ocorreu em macOS/arm64; diferenças de sistema e build devem ser registradas.

## Segurança

Os executores chamam ferramentas locais sobre fixtures e escrevem saídas detalhadas, incluindo comandos, versões, tempos e stdout/stderr. Use uma cópia de trabalho e diretórios de saída inexistentes. Não forneça credenciais nem aponte para clusters, registries ou dados de produção. Os comandos não implantam políticas em Kubernetes.

## Instalação

Clone este repositório e entre neste diretório. Obtenha as versões de OPA, Gator e Kyverno CLI indicadas acima e confirme os hashes de distribuição conforme `PROVENIENCIA.json`. Compile o parser:

```sh
(cd parser && go build -o /tmp/p40-reference-check .)
```

Confira a integridade dos arquivos do diretório com `shasum -a 256 -c SHA256SUMS` (ou `sha256sum -c SHA256SUMS` no Linux).

## Teste mínimo

Confira a sintaxe dos quatro scripts principais sem executar as ferramentas:

```sh
python3 -m py_compile executar.py executar_reparo.py analisar.py analisar_reparo.py
```

## Experimentos

Para repetir a grade original e reconstituir as decisões:

```sh
python3 executar.py --opa /caminho/opa --gator /caminho/gator \
  --kyverno /caminho/kyverno --parser /tmp/p40-reference-check \
  --out /tmp/p40-execucao
python3 analisar.py /tmp/p40-execucao /tmp/p40-resumo.json
```

Para a adaptação e transferência:

```sh
python3 executar_reparo.py --gator /caminho/gator \
  --kyverno /caminho/kyverno --parser /tmp/p40-reference-check \
  --out /tmp/p40-reparo
python3 analisar_reparo.py /tmp/p40-reparo /tmp/p40-resumo-reparo.json
```

A qualificação inicial é opcional e usa `qualification.json` com a opção `--qualification`. Os executores recusam diretórios existentes; mantenha as novas saídas separadas das estatísticas agregadas publicadas na raiz. A seleção cobre uma família de políticas, não estima prevalência de defeitos nem mede o custo de um webhook.

## Licença

Código próprio sob MIT, conforme `LICENSE`. As políticas e testes em `fontes/` preservam as licenças de origem.
