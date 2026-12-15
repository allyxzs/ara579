# ARA 579 · Relações Públicas

![Demonstração do ARA 579](assets/demo.gif)

<img src="assets/logo.svg" alt="Logo do ARA 579: microfone de coletiva com cubo 579" width="120" align="right">

> **A sala de imprensa que mora na sua máquina** — releases, reputação e
> gestão de crise, sem mandar nada para a nuvem.

ARA 579 · Relações Públicas — imprensa, reputação e gestão de crise
(família ARA 5xx). Um agente local e privado, em Python (só biblioteca
padrão, zero dependências), para organizar o trabalho de assessoria de
imprensa a partir dos registros que **você** mantém: nenhum veículo é
consultado, nenhuma menção é buscada na rede e nenhum e-mail é enviado.

## O que ele faz

- **Releases com fluxo de status validado** — `rascunho → revisão →
  aprovado → enviado → publicado` (voltar para revisão é permitido, pular
  etapa não). O painel lista os prontos para envio e os atrasados em
  relação à data-alvo.
- **Contatos de imprensa priorizados** — quem merece contato primeiro:
  `prioridade = relacionamento (1–5) × 10 + dias sem contato` (teto de 60).
- **Menções registradas e tom** — positivo, neutro ou negativo, com alcance
  estimado. O **índice de reputação** (0–100) é a média do peso do tom
  (positivo 1, neutro 0,5, negativo 0) ponderada pelo alcance; sem
  menções, o índice é `null` — reputação não se inventa.
- **Checklist de crise** — percentual feito, itens críticos pendentes
  ordenados por prazo e uma leitura de prontidão por regra declarada
  (`critico`, `em_andamento`, `quase`, `pronto`).

## A sala de imprensa

A interface é uma coletiva de imprensa: parede de logotipos repetidos ao
fundo, mesa de madeira com **seis microfones de cubo colorido** que são os
indicadores (clique num microfone para filtrar os releases pelo status),
releases como **folhas de papel carimbadas** com o status, contatos como
**crachás de imprensa** pendurados e o checklist de crise numa **prancheta**
cujos itens você marca e desmarca — a prontidão é recalculada na hora pela
API local.

![Print da sala de imprensa](assets/print.png)

![Menções por tom nos últimos 7 dias](assets/grafico.svg)

## Demo (saída real, dados fictícios)

`./bin/ara579 demo` — determinística, offline, data de referência fixa
2026-12-15, veículos e pessoas inventados:

```json
{
  "agente": "ARA 579 Relações Públicas",
  "data_referencia": "2026-12-15",
  "aviso": "dados fictícios; nada é buscado nem enviado pela rede",
  "painel": {
    "releases": {
      "total": 5,
      "por_status": {"rascunho": 1, "revisao": 1, "aprovado": 1,
                     "enviado": 1, "publicado": 1},
      "prontos_para_envio": ["Nova unidade de atendimento abre em janeiro"],
      "atrasados": [{"titulo": "Relatório anual de transparência",
                     "status": "rascunho", "data_alvo": "2026-12-10",
                     "dias_atraso": 5}]
    },
    "mencoes": {
      "total": 8,
      "por_tom": {"positivo": 4, "neutro": 3, "negativo": 1},
      "alcance_total_estimado": 86000,
      "indice_reputacao": 60.5
    },
    "crise": {
      "severidade": "media", "feitos": 3, "total_itens": 6,
      "percentual_feito": 50, "nivel": "critico",
      "criticos_pendentes": ["Publicar nota oficial no canal próprio"]
    }
  }
}
```

(Trecho conferido da saída completa, que também traz a série diária de
7 dias, os veículos e os contatos prioritários — a primeira da fila é a
fictícia Lúcia Repórter, prioridade 75.)

## Como rodar

Requer Python 3.10+. Sem instalar nada:

```bash
./bin/ara579 demo                                   # demonstração
./bin/ara579 serve                                  # http://127.0.0.1:5790
./bin/ara579 painel exemplo/painel.json --hoje 2026-12-15
./bin/ara579 crise exemplo/painel.json
./bin/ara579 avancar "Meu release" revisao aprovado
./bin/ara579 grafico assets/grafico.svg
./bin/ara579 --version
make check                                          # testes + demo + diff do gráfico
```

O arquivo de entrada do comando `painel` é um JSON com `releases`,
`contatos`, `mencoes` e `crise` — veja `exemplo/painel.json` (fictício).

## API local (só 127.0.0.1:5790)

| Rota | O que devolve |
|---|---|
| `GET /` | a sala de imprensa |
| `GET /api/health` | `{"ok": true, "agente": "ara579", "porta": 5790}` |
| `GET /api/demo` | demo completa (painel + registros fictícios) |
| `POST /api/painel` | painel a partir do JSON enviado (vazio = demo) |
| `POST /api/crise` | avaliação do checklist enviado |
| `POST /api/avancar` | `{"release": {...}, "novo_status": "aprovado"}` |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem o fluxo de status (inclusive transição inválida), o índice de
reputação ponderado, a prioridade de contatos, o checklist de crise, a
demo/gráfico determinísticos e o servidor (health, demo, página e POSTs).

## Privacidade e limites honestos

- Servidor **só em 127.0.0.1**, sem rede externa, sem CDN, sem telemetria.
- Ele **não** monitora veículos, não busca menções, não envia releases nem
  e-mails: organiza e calcula sobre o que você registrar.
- O índice de reputação e a leitura de crise são regras simples e
  declaradas no código — apoio à organização, não consultoria de
  comunicação nem garantia de resultado com a imprensa.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja `LICENSE`.
