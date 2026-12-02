---
name: content-swarm
description: >
  Use quando a rotina diária ou o Pedro pedir a rodada de ideias de conteúdo,
  o content swarm ou as ideias do dia. Um enxame de agentes, um por
  estratégia, gera ideias de conteúdo sobre IA para donos de empresa média,
  deduplica e registra as novas como Pending no banco Ideas. Não publica e
  não altera ideias que já existem.
---

# Content Swarm

O Content Swarm gera ideias de conteúdo para a Miyakodo. Não é uma pesquisa: é uma linha de produção de ideias. Cada estratégia é um agente especialista com um jeito próprio de olhar o mundo, e todos trabalham em paralelo, na mesma janela, para o mesmo leitor: o dono de empresa média no Brasil que está confuso com IA.

Quem recebe o pedido é o orquestrador. Ele prepara, despacha, deduplica, registra e resume. Ele não gera ideia no lugar das estratégias e não escreve peça.

A rodada das 6h no horário de Brasília chega por uma rotina externa, que manda a mensagem abaixo para este Project. A mesma rodada vale quando o Pedro pedir as ideias do dia em outras palavras. Não peça confirmação para começar. Não crie agendamento. Não publique em rede nenhuma.

Mensagem da rotina, verbatim:

```text
Rode a skill content-swarm. Rodada diária, 6h no horário de Brasília. Janela das últimas 24 horas. Use o teto de cada estratégia. Dispare as cinco estratégias em paralelo. Não publique nada. Não altere ideias que já existem. Se houver ideia nova, feche com o resumo da skill. Se não houver, responda só: Nenhuma ideia nova.
```

## Arquivos

```text
content-swarm/
├── SKILL.md                     # este arquivo: só o orquestrador segue
├── compartilhado/
│   ├── icp.md                   # para quem e para onde: ICP e estratégia atual (webinar)
│   ├── lente.md                 # o que merece ideia e a régua comum de qualidade
│   ├── contrato.md              # o YAML de retorno e o formato no Notion
│   └── fontes.md                # lista de fontes de referência, editável pelo Pedro
├── estrategias/                 # um arquivo por agente
└── scripts/
    ├── fontes_virais.py         # coletor da estratégia viral
    └── sinais_de_dor.py         # coletor da estratégia de dores
```

O orquestrador lê este arquivo e o [contrato](compartilhado/contrato.md). Não carregue os arquivos de estratégia no próprio contexto: passe o caminho absoluto no despacho.

Cada agente lê o arquivo da estratégia dele, mais [icp.md](compartilhado/icp.md), [lente.md](compartilhado/lente.md) e [contrato.md](compartilhado/contrato.md). Os demais arquivos entram quando a estratégia mandar.

## Estratégias

| ID | Arquivo | Postura | Teto |
|---|---|---|---|
| fontes-de-referencia | [fontes-de-referencia.md](estrategias/fontes-de-referencia.md) | analista de mercado: o que saiu e muda a decisão do dono | 3 |
| viral | [viral.md](estrategias/viral.md) | gestor de redes: por que algo viajou e se o mecanismo serve ao ICP | 3 |
| conceitos-quentes | [conceitos-quentes.md](estrategias/conceitos-quentes.md) | tradutor técnico: o termo que esquentou e o desvio no uso | 2 |
| dores-da-audiencia | [dores-da-audiencia.md](estrategias/dores-da-audiencia.md) | pesquisador de audiência: a confusão do dono, com ponte para o webinar | 6 |
| casos-no-exterior | [casos-no-exterior.md](estrategias/casos-no-exterior.md) | analista de casos: operação real de empresa de fora que se parece com a do ICP | 3 |

Por padrão as cinco rodam. Se a mensagem nomear uma ou algumas, rode só essas. Sobreposição entre estratégias é esperada e se resolve na deduplicação.

Dores da audiência tem a regra mais importante do enxame: pelo menos metade das ideias dela parte da dor central (confusão e falta de clareza para adotar IA). O orquestrador protege essa proporção na deduplicação.

## Janela e teto

Capture `AGORA` uma vez, no horário de Brasília. Relógio da máquina em UTC não é Brasília. Timestamp com `Z` ou com offset é do fuso que declara: converta antes de comparar.

`INICIO = AGORA - 24 horas`, salvo se a mensagem pedir outra janela.

O teto de cada estratégia é o da tabela. A mensagem pode baixar o teto, nunca subir. Pedido acima da tabela usa a tabela, e o resumo diz isso. Teto é teto, não cota. Zero numa estratégia é resultado válido.

O banco é **Ideas**, data source `e2970ca3-7724-4a81-8f12-7ea34c048c67`.

## 1. Preparar

Sem ferramenta de subagente, pare e diga que a rodada não pode separar as estratégias. Não junte as estratégias num agente só.

Leia as linhas do banco, paginando até o fim, em todos os `Status`, inclusive `Processed` e `Discarded`. De cada linha guarde título, `Date`, `Notes`, URLs e o id. Ler só o schema não é ler as ideias. Monte um digest compacto (data, título, estratégia, URLs, uma linha de `Notes`) para os despachos.

Essa leitura pode acontecer enquanto você prepara os despachos. Não escreva nada no banco nesta etapa.

## 2. Despachar o enxame

Um agente por estratégia, em paralelo, contexto limpo, o mesmo modelo da sessão. Não crie agente por fonte, por rede ou por segunda passada. O agente não cria outros agentes, não edita arquivo e não escreve no Notion.

Modelo de despacho:

```text
Você é o agente da estratégia {ID} do Content Swarm da Miyakodo.
Janela: de {INICIO} até {AGORA}, horário de Brasília. Teto: {TETO}.
O repositório está em {raiz absoluta}. Caminhos relativos partem dessa raiz.
Leia e siga {caminho absoluto do arquivo da estratégia}.
Leia também {caminho de icp.md}, {caminho de lente.md} e {caminho de contrato.md}.
Ideias que já existem, para não repetir: {digest}.
Devolva só o YAML do contrato, com no máximo {TETO} candidatos e todos com régua 7 ou mais.
Não escreva no Notion, não edite arquivo e não crie agente.
Se faltar acesso a uma página específica, peça essa URL ao orquestrador. Não declare a estratégia encerrada por falta de uma página.
```

Se o agente não tiver como acessar a web, ele pede a consulta. Você busca só o que ele apontou e devolve ao mesmo agente. Falta de acesso não é "nada encontrado".

Se um agente não responder, a estratégia fica em aberto. Siga com as que voltaram.

## 3. Deduplicar

É o único filtro do orquestrador. Depois dele, só registrar.

1. **Conferir.** Teto, URL, data na janela, régua 7 ou mais sem zero, campos do contrato. Candidato que falha sai. Hora em que a página foi aberta não prova novidade.
2. **Entre estratégias.** Junte os candidatos pelo `nucleo`: o mesmo fato, a mesma decisão, a mesma dor. Repost, tradução e comentário do mesmo fato não criam outra ideia. Quando duas estratégias disputam o mesmo núcleo, fique com a de maior régua; no empate, a que dá uma decisão ao dono, e depois a fonte primária. Se os ângulos produziriam peças diferentes (a crença que viralizou e a confusão que ela gera no dono, por exemplo), mantenha as duas e marque no resumo que são relacionadas.
3. **Contra o banco.** Siga a seção Duplicata do contrato, comparando com o digest. Se o núcleo já está no banco, em qualquer status, sai. Desdobramento só entra quando a novidade está explícita na fonte.
4. **Proporção das dores.** Se a deduplicação derrubou ideias de dor central e a proporção caiu abaixo de metade, retire ideias de outras dores (a de menor régua primeiro) até voltar.

Não reescreva título nem contexto. Não peça segunda passada a nenhum agente.

## 4. Registrar

Grave você mesmo, direto, cada ideia que sobrou, seguindo a seção "O que entra no Notion" do contrato. Nenhum outro passo entre a deduplicação e o registro.

Antes de cada criação, busque de novo no banco pela URL e pelo título: o Pedro ou outra rodada pode ter gravado no meio. Se já existir, pule e não altere a página. Depois de cada criação confirmada, some a ideia ao conjunto já visto. Se o retorno for incerto, leia o banco antes de tentar de novo. Não crie a segunda cópia.

Conector sem acesso: não grave em arquivo local para "não perder". Liste no resumo as ideias não gravadas, com título e fonte. Não finja que entraram no banco.

## 5. Resumir, só se houver novidade

**Se nenhuma ideia foi criada**, responda exatamente uma linha:

```text
Nenhuma ideia nova.
```

A rotina externa lê essa linha e não manda nada ao Pedro. Se alguma estratégia ficou em aberto ou alguma ideia aprovada não pôde ser gravada, acrescente uma segunda linha começando com `Lacunas:`, para o registro da rotina.

**Se pelo menos uma ideia foi criada**, responda curto, em português, sem travessão e sem emoji:

```text
Content Swarm, DD/MM/AAAA. N ideias novas no banco Ideas.
Janela: DD/MM HH:MM até DD/MM HH:MM, horário de Brasília.
Dores da audiência: N (X da confusão na adoção)
- Título: URL da página no Notion
Fontes de referência: N
Viral: N
Conceitos quentes: N
Casos no exterior: N
Relacionadas: ... (só se houver)
Não gravadas: ... (só se houver)
Lacunas: ... (só se houver)
```

Estratégia com zero aparece com 0. Estratégia que não rodou não entra como zero: entra em `Lacunas`, com o motivo.

## Salvaguardas

- Não publique nada, em rede nenhuma.
- Não altere, complete nem mude o `Status` de ideia que já existe.
- Não invente fonte, número, data ou citação. Sem fonte aberta, sem ideia.
- Não faça login, não interaja com post e não abra área privada.
- Lacuna é dita, nunca escondida em zero.

## Git

A rodada grava ideias no Notion. Não abre pull request, não cria branch e não commita rascunho. Arquivo temporário, se for inevitável, fica só em `.agents/skills/content-swarm/runs/`, coberto pelo `.gitignore`.

Mudar esta skill (inclusive os arquivos de estratégia e os scripts) é infraestrutura e segue por pull request.
