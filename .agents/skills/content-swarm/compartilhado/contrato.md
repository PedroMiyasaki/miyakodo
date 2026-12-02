# Contrato da ideia incipiente

O orquestrador e todo agente do enxame leem este arquivo. O agente de estratégia devolve candidatos. Só o orquestrador grava, e só a lista que sobrou da deduplicação.

## O que o agente devolve

Um YAML por estratégia. Texto em português. No máximo o teto recebido. Zero candidatos é válido.

```yaml
estrategia: ID recebido
cobertura:
  status: completa | parcial | vazia
  consultadas: [] # URLs efetivamente abertas
  lacunas: [] # o que não deu para abrir, com o motivo
  descartes: [] # até 5 achados fortes que caíram, com o motivo em meia frase
candidatos:
  - titulo: até 10 palavras, em português, na língua do dono
    contexto: uma a três frases. O fato, a consequência para o dono e o limite. Sem roteiro.
    fonte: URL direta da fonte que sustenta a ideia
    formato_sugerido: Reel | IG Carousel | Thread | LinkedIn Post | Substack
    acp: "A · Audience" # ou "C · Community". Nunca "P · Product".
    nucleo: meia dúzia de palavras para achar duplicata
    publicado_em: data do fato ou do sinal, com o fuso conhecido, ou null
    regua: "R2 D2 T1 F2 P2 = 9"
    por_que_entrou: uma frase com o critério da estratégia. Não vai para o Notion.
    dor: central | "outra: <nome da dor>" # só em dores-da-audiencia
    angulo: o ângulo da dor central, da lista da estratégia # só em dores-da-audiencia, dor central
    ponte_webinar: parte da ementa que resolve a dor, em meia frase # opcional; obrigatório na dor central
```

`completa`: deu para julgar. Pode terminar em zero. `parcial`: houve trabalho e ficou lacuna material. `vazia`: a estratégia rodou e nada passou na lente. Não use `vazia` para esconder página que não abriu. Isso é `parcial`.

`descartes` mostra que houve julgamento. Não é lista de tudo o que você viu.

`por_que_entrou` carrega o critério da estratégia: a decisão (fontes), o mecanismo da circulação (viral), o uso ou a confusão do termo (conceitos), o padrão da dor (dores), o desenho e o encaixe no ICP (casos).

`acp` nunca é `P · Product`. O enxame não registra caso medido do próprio Pedro.

- `A · Audience`: o dono que não acompanha o Pedro reconhece o problema ou a decisão no título.
- `C · Community`: o título só fecha para quem já usa o vocabulário da escola (evals, harness, MCP, engenharia de contexto) e a tradução ainda depende desse termo.

Prefira `A · Audience` quando o título consegue dispensar o jargão. Copie o valor com o ponto médio, como está no banco.

## O que entra no Notion

Banco **Ideas**, data source `e2970ca3-7724-4a81-8f12-7ea34c048c67`. Crie uma página nova. Não atualize página existente. Não mude `Status` de quem já está no banco. Não publique.

| Campo | Valor |
|---|---|
| `Idea` | O `titulo`, até 10 palavras |
| `Date` | Data de hoje no horário de Brasília, ISO (`AAAA-MM-DD`) |
| `Status` | `Pending` |
| `ACP Phase` | O `acp` aprovado |
| `Format` | Vazio. O palpite fica nas notas |
| `Notes` | O bloco abaixo, e nada mais |

```text
Contexto: <uma a três frases>
Fonte: <url>
Estratégia: <nome da estratégia>
Formato sugerido: <valor de formato_sugerido>
Ponte com o webinar: <ponte_webinar>
```

A última linha só entra quando o candidato tem `ponte_webinar`. Nas dores, o nome da estratégia leva a dor entre parênteses: `Dores da audiência (confusão na adoção)` ou `Dores da audiência (<nome da outra dor>)`.

Nomes das estratégias nas notas: Fontes de referência, Viral, Conceitos quentes, Dores da audiência, Casos no exterior.

Não crie propriedade nova. Não cole a peça original. Não acrescente gancho, CTA nem recomendação de canal além do formato sugerido. `regua`, `nucleo`, `angulo` e `por_que_entrou` não vão para o Notion.

## Duplicata

Considere duplicata:

- a mesma URL, depois de tirar rastreamento (`utm`, `fbclid`, `igshid`, `si` e equivalentes), mantendo parâmetro que identifica o conteúdo
- o mesmo núcleo já coberto por `Idea` ou `Notes`, em qualquer status, inclusive `Processed` e `Discarded`

Não são duplicata: o mesmo domínio, a mesma empresa, o mesmo termo genérico. Um ângulo novo da dor central também não é duplicata de outro ângulo, desde que a peça que sairia dele seja outra. Página atualizada só é ideia nova quando o desdobramento está na fonte.

Se for duplicata, pule. Não edite a linha antiga. Não "complete" a nota dela. Se a criação voltar incerta, leia o banco antes de repetir.

## O que não fazer

Não preencha cota. Não devolva candidato abaixo da régua. Não grave nada no Notion de dentro de um agente de estratégia. Não altere arquivo da skill, do webinar ou de `posts/`. Não abra pull request.
