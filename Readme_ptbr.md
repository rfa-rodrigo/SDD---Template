# Template SDD

Spec-driven development em seis estágios: **prd → spec → plan → tasks → execute → archive**. O artefato escrito é autoritativo, o código é derivado dele, e cada estágio tem um portão de aprovação humana antes do próximo começar.

## Instalação

Rode o instalador. De dentro da pasta do projeto, ou de qualquer lugar, informando a pasta:

```
python3 instalar.py
python3 instalar.py /caminho/do/projeto
```

A primeira coisa que ele faz é perguntar se o projeto tem trabalho cíclico. Depois cria as pastas, escreve as skills, os modelos, os agentes, a trava, a memória do projeto e o `CLAUDE.md`, registra a trava em `.claude/settings.json` e relata o que criou. Nenhum agente participa da instalação. Ao terminar, abra uma sessão nova do Claude Code na pasta: `CLAUDE.md`, skills, agentes e trava só valem em sessão aberta depois da instalação.

O `CLAUDE.md` traz as diretrizes de comportamento que valem para todas as sessões. Ele só é criado quando o projeto ainda não tem um: `CLAUDE.md` que já existe na raiz fica como está.

O instalador precisa do Python 3.8 ou mais novo e de nada além da biblioteca padrão: não baixa nada, não pede rede e não depende de ferramenta de terceiro. O `requirements.txt` existe para registrar isso, e não lista pacote nenhum. A trava também é um script em Python: o Claude Code a chama pelo comando `python3`, que precisa estar disponível na máquina em toda sessão. Instalador e trava foram testados em Linux; em Windows, não.

**Atualização.** Rodado numa pasta em que o método já está, o instalador lista o que vai sobrescrever e pergunta se é para atualizar. Com o sim, ele sobrescreve as skills, os modelos, os agentes e a trava com a versão que carrega — o que tiver sido alterado à mão nesses arquivos se perde — e cria o que faltar. Não toca nos artefatos em `.spec/specs/`, na memória do projeto, em `resources/` nem no `CLAUDE.md` que já existir. Com rodada de execução em curso ele se recusa e não altera nada: feche a rodada pela skill `execute` e rode de novo. Também se recusa se houver em `.spec/specs/` artefato com o nome antigo, `PDR-`: renomeie para `PRD-` e rode de novo.

## O que o instalador entrega

O `instalar.py` é um arquivo só e a fonte única do método: o texto de cada skill, de cada modelo e de cada agente, a memória em branco, o `CLAUDE.md` e o código da trava estão embutidos nele, e é dele que saem, iguais em toda instalação. Uma skill é um arquivo: `.claude/skills/<nome>/SKILL.md`, com `name` e `description` no cabeçalho e as instruções no corpo.

A `description` é o que decide quando a skill dispara, e as seis dizem por escrito que só disparam por invocação explícita do usuário. É o portão do fluxo: skill que dispara porque o assunto surgiu começa a entrevistar, planejar ou executar sem ninguém ter pedido. Por isso o texto vem pronto, em vez de ser redigido a cada instalação.

```
projeto/
├── CLAUDE.md            as diretrizes de comportamento, lidas em toda sessão
├── .claude/
│   ├── skills/          prd, spec, plan, tasks, execute, archive
│   ├── agents/
│   │   ├── revisor.md            audita a adequação do conteúdo, só leitura
│   │   ├── revisor-premissas.md  confere as premissas das etapas anteriores, só leitura
│   │   └── executor.md           executa uma tarefa por vez, único que escreve código
│   └── hooks/
│       └── sdd_trava.py          a trava: nega promoção sem revisão limpa
├── .spec/
│   ├── specs/           os artefatos da feature em andamento
│   │   └── archive/     uma pasta por feature concluída
│   ├── templates/       prd, spec, plan, tasks, exec
│   ├── recibos/         o registro de cada revisão, escrito pela trava
│   └── shared/
│       └── memory.md      o que atravessa features
└── resources/           a raiz do código
    └── archive/         só em projeto com trabalho cíclico
```

Na instalação, a primeira pergunta é se o projeto tem trabalho cíclico: a mesma tarefa repetida de tempos em tempos sobre arquivos diferentes. Se tiver, o instalador cria `resources/archive/`, onde ficam guardados os arquivos dos ciclos já feitos: terminado um ciclo, você move para lá os arquivos daquele ciclo, e `resources/` fica pronto para o próximo. Quem move é sempre você — nenhuma skill do fluxo move ou arquiva nada ali. Em projeto sem trabalho cíclico, `resources/` é fixo e a pasta não existe. A atualização não repete a pergunta: se o projeto passou a ter trabalho cíclico, crie a pasta à mão. Não confundir com `.spec/specs/archive/`, que guarda os artefatos das features.

## O fluxo

Cada estágio roda, você confere, e só então o próximo começa. Nenhum dispara atrás do anterior, e nenhum se autoaprova.

    /prd        conduz a conversa e registra a decisão      → PRD-<NNN>
    /spec       pesquisa, prova viabilidade, especifica      → SPEC-<NNN>
    /plan       lê o código e desenha a engenharia          → PLAN-<NNN>
    /tasks      decompõe em tarefas atômicas com checkbox   → TASKS-<NNN>
    /execute    executa, isolado, e registra o que houve    → EXEC-<NNN>
    /archive    arquiva os artefatos e registra a memória da feature

Os cinco artefatos vivem em `.spec/specs/` e carregam o mesmo `<NNN>` — o ID da feature, perguntado ao usuário no PRD e conferido contra as features ativas **e** arquivadas antes de ser aceito. O slug segue o mesmo caminho: nasce no PRD e é repetido, sem alteração, por todos os artefatos seguintes e pela pasta arquivada.

## As ideias que sustentam o fluxo

**Decidir e especificar são coisas diferentes.** O PRD fixa a decisão e o porquê; a spec fixa o como. Uma spec que decide o que o PRD não decidiu é achado bloqueante — isso é PRD novo, não spec maior.

**Viabilidade antes de proposta.** A `spec` pesquisa a internet antes de propor: repositório, documentação oficial, notas de versão, licença. Abrir a fonte é obrigatório — nada citado só pelo resultado de busca. Para cada abordagem ela lista o que precisa ser verdade para funcionar e confirma item por item numa fonte que abriu. O que não se confirma vira risco declarado ou derruba a abordagem.

**A verificação nasce antes do código.** Toda etapa do plano e toda tarefa carregam a verificação que prova que funcionou — na tarefa, um comando literal — e o resultado que aprova. Etapa cuja verificação você não sabe nomear está grande demais ou mal definida.

**Paralelismo é derivado, não desejado.** Duas tarefas só correm juntas se não houver dependência entre elas, se não escreverem no mesmo arquivo e se não usarem o mesmo recurso. Escrita no mesmo arquivo é dependência mesmo sem dependência lógica; e o que o comando de verificação escreve — lockfile, cache, `dist/`, cobertura — conta como escrita. É assim que se descobre que rodar `install` em paralelo nunca foi paralelo.

Derivado, e ainda assim opcional: o arquivo de tarefas carrega um campo `Paralelismo`, que nasce `não` e só vira `sim` se você liberar em palavras. Ele governa o despacho, nunca a análise — os blocos continuam sendo montados e conferidos dos dois jeitos, porque é a montagem do bloco que prova que as dependências estão certas. Rodar em série é sempre seguro; o campo existe para que paralelizar seja escolha sua, e não padrão do agente.

**Atômico não é minúsculo.** É indivisível sem perder valor: uma mudança que se verifica sozinha e caberia num commit. Oito passos que só valem juntos eram um.

**A cerimônia não se paga em tudo.** O ciclo vale para trabalho multi-sessão, com invariantes que não podem quebrar, ou que vai ser retomado daqui a meses. Trabalho trivial fica de fora.

## Contra a contaminação

O pesadelo do fluxo é o agente fazer o que ninguém pediu. A defesa é em quatro camadas, e é literal.

**Isolamento.** Toda tarefa roda no subagente `executor`, mesmo quando é a única do bloco. Ele recebe o texto da tarefa — e, quando a tarefa parou antes, o complemento que o orquestrador tirou da documentação — e nada mais: não vê o PRD, a spec, o plano, as outras tarefas nem a conversa. O que não está escrito ali não existe para ele. Quem orquestra não executa.

**Declaração de escopo literal.** Todo despacho termina com o mesmo bloco, copiado sem adaptar: apenas os arquivos listados, nada de consertar o que está errado ao lado, nada de teste, documentação, formatação ou refatoração não pedidos, e verificação que falha é parada — nunca ajuste da verificação. Isso não é enfeite: sem declaração explícita de escopo no prompt, a taxa de ação fora do pedido em agentes de código sobe de perto de zero para perto de um em seis.

**Prova por inventário.** Antes de começar, a execução registra caminho, tamanho e data de todo arquivo em `resources/`, e guarda essa lista num arquivo próprio. Ao fim de **cada bloco** — não só no fim da rodada — ela compara. Tudo que mudou tem de estar na união dos arquivos declarados nas tarefas executadas. O relatório do subagente é o que ele diz ter feito; o inventário é o que aconteceu. O que uma ferramenta grava por conta própria — cache, bytecode, temporário de sincronizador — é resíduo: fica anotado e a rodada segue. Contaminação é código, dado ou documento alterado sem tarefa que o declare, e essa para a rodada.

**A válvula.** O executor vai ver coisa errada que não é dele. Não conserta: registra em **Achados**, com onde está e por que importa, marcado como não executado. É onde a vontade de consertar vira insumo para a próxima rodada em vez de estrago nesta. O `revisor` audita exatamente isso — achado descrevendo algo no mesmo arquivo que a rodada alterou fora da tarefa é conserto disfarçado, e é bloqueante.

## A execução não pergunta

Você aprovou o PRD, a spec, o plano e as tarefas, e cada um passou pelo revisor. A execução existe para entregar o que eles decidiram, não para devolver a decisão a você. Durante a rodada o orquestrador não pergunta nada: aprovar o arquivo de tarefas autorizou o que está escrito nele, inclusive os comandos destrutivos e os gastos, que a skill `tasks` lista à parte na hora da aprovação.

Tarefa que para volta para a documentação, não para você. Se quem executou errou, a tarefa é redespachada. Se o defeito é da tarefa — caminho errado, instrução que falta, verificação que falha por causa do ambiente —, o orquestrador busca a resposta no plano, na spec, no PRD e na memória, escreve o complemento e redespacha, deixando o rastro em Desvios. Fica pendente o que nenhum documento responde, o que contrariaria o PRD ou a spec, o que depende de algo que só você tem, e a tarefa que parou três vezes na mesma rodada. E tarefa pendente não derruba a rodada: tudo o que não depende dela roda até o fim.

No fim vem um relatório e, se sobrou pendência, um lote só: o que houve, o que muda na entrega e a recomendação, em linguagem comum, com a opção de seguir todas as recomendações. Pergunta cuja resposta não muda a entrega não é feita.

## Os revisores

São dois subagentes, ambos com `tools: Read, Grep, Glob`. O `revisor` confere a adequação do conteúdo: lê o artefato e o modelo, procura defeitos numa **lista fechada** e abre as fontes que o artefato cita, para ver se o que está afirmado bate com elas. O `revisor-premissas` confere se o artefato respeita o que foi estabelecido antes dele. Os dois reportam por severidade, nunca corrigem, nunca julgam o mérito da decisão, nunca comentam estilo, e podem — devem — responder `Nenhum defeito encontrado.`

A lista fechada é o ponto. Um revisor solto, com a missão de "ver se dá para melhorar", sempre acha algo, porque melhoria é ilimitada; o retorno vira ruído genérico e por volta do terceiro uso você aprende a ignorá-lo. Cada etapa tem a sua lista, com cada defeito nomeado e a severidade marcada item por item: PRD com 8 itens, SPEC com 14, PLAN com 15, TASKS com 22, EXEC com 20, ARCHIVE com 9. Etapa que não estiver na lista, ele recusa em vez de improvisar critério.

E ele serve porque é cego: quem escreveu o artefato tinha a conversa inteira no contexto, e por isso não enxerga o que falta. O revisor não recebe a conversa, só os arquivos — que é a condição de quem vai ler daqui a um ano.

**A revisão é um laço, e só termina limpa.** A skill corrige os achados bloqueantes e graves e chama os dois revisores de novo, em invocações novas, até ambos devolverem zero bloqueantes e zero graves sobre a mesma versão do arquivo. Não há número máximo de voltas, e antes disso nada é entregue: a skill não pede a sua revisão nem promove o `Status`, porque não adianta apresentar ao autor um artefato que se sabe estar com defeito. No arquivamento o laço é o mesmo, só com o `revisor`.

O que a skill não corrige sozinha chega a você como pergunta ou como bloqueio, nunca como artefato com defeito dentro. São até três casos: achado que depende de resposta sua; achado que voltou depois de corrigido; e achado que nasce no artefato de origem — esse bloqueia a etapa até a origem ser consertada, porque artefato já aprovado a skill não edita.

Na execução, o revisor audita o log, não a rodada: log que registra uma falha com fidelidade está certo, errado é o log que a esconde. Fato que o log não desfaz — ordem violada, instalação feita pelo executor, comando trocado — vai para Desvios com o que o orquestrador fez para a entrega continuar valendo, e o laço se fecha sem esperar você. Viram pendência a contaminação, a entrega que contraria o PRD ou a spec sem que a documentação diga como consertar, e o achado que volta depois de corrigido; a rodada só fecha `concluída` sem pendência aberta.

A severidade é do item, não do revisor: cada item da lista traz a sua, para que zero bloqueantes e zero graves seja o mesmo critério em toda volta. Observação fica fora do laço: chega a você, que decide.

**As premissas.** É de etapa em etapa que a feature vira outra coisa sem ninguém ter decidido. Por isso o `revisor-premissas` confere cada artefato contra tudo o que veio antes: o PRD contra o pedido original, guardado no próprio PRD com as suas palavras; a spec contra o PRD; o plano contra o PRD e a spec; as tarefas contra o PRD, a spec e o plano; e o log da execução contra os quatro. Ele acusa premissa contrariada, sem cobertura ou enfraquecida, acréscimo que ninguém pediu e invasão do que ficou fora de escopo — a menos que o próprio artefato registre o desvio. Na execução, registrar não basta: o desvio que a documentação não diz como consertar vira pendência e espera a sua resposta. Já o caso que ninguém reproduziu, e o limite que programa nenhum venceria, ficam anotados no log e não viram pergunta.

## A trava

Instrução se esquece: sessão longa perde o texto da skill, e o artefato acaba aprovado numa versão que nenhum revisor leu. Por isso a revisão não depende só de o agente obedecer. A trava é um script que o Claude Code chama sozinho, por hooks do projeto, e que o agente não tem como pular.

Quando um revisor termina, a trava grava um recibo com o veredito e a impressão digital da versão que ele leu. Quando o agente tenta promover o `Status` de um artefato, ela confere: sem recibo de zero bloqueantes e zero graves dos dois revisores para o conteúdo exato do arquivo, a edição é negada. Ficam fora dessa conta só o que muda na aprovação e na execução: `Status`, `Aprovado por`, as caixas e a linha de Progresso. E se o agente tentar encerrar o turno com artefato promovido sem revisão limpa, ela devolve o turno a ele, dizendo o que faltou e mandando reler a skill. Ela também avisa, uma vez, quando ele pergunta pela sua aprovação e o artefato em que está trabalhando mudou depois da última revisão; esse aviso é reforço, e a garantia continua sendo a promoção negada.

## Os portões

Todo artefato carrega `Status` no topo, e é esse campo, não a memória da conversa, que a etapa seguinte lê. O PRD nasce `proposto` e a spec exige `aceito`; a spec nasce `rascunho` e o plano exige `aprovada`; e assim por diante.

Quem promove é a própria skill, **depois** de o usuário aprovar em palavras. Nunca por conta própria, nunca tratando silêncio como aprovação. Artefato que chega com o status já avançado sem registro da aprovação é achado bloqueante em todas as etapas.

Aprovação não é trava: artefato aprovado se corrige reabrindo. Nas quatro primeiras etapas, invocar a skill quando o artefato dela já existe é reabertura — o `Status` volta ao inicial, a correção passa pelo laço do revisor e pela sua aprovação de novo, e os artefatos posteriores da feature voltam a `rascunho`, porque foram escritos sobre o que mudou. Depois que a execução começou, só o plano e as tarefas reabrem, com a rodada fechada, e o que já foi executado não se reescreve: a correção entra como etapa ou tarefa nova. Mudar a decisão ou a spec com código já escrito é feature nova. Mudança que você pedir na revisão, em vez de aprovar, também reabre o laço.

## O que atravessa features

`.spec/shared/memory.md` é a memória do projeto e o único arquivo que não é clonado: é preenchido no lugar, pelo `archive`, entrada por entrada, e só com o seu sim. Vocabulário, stack e versões fixadas, convenções, invariantes, limites e políticas, decisões permanentes, **caminhos já tentados** e armadilhas conhecidas.

O PRD, a spec e o plano o leem antes de qualquer pergunta, e o que está lá não se rediscute a cada rodada — contradizê-lo é achado a reportar, não escolha a fazer. Seção com campos entre `<>` está vazia: placeholder não é convenção, não é invariante e não é decisão.

No arquivamento, o `archive` relê o que a feature ensinou e propõe o que sobe. O critério é um só: **vale para a próxima feature?** Se vale só para esta, fica no README da pasta arquivada. Você aprova entrada por entrada, e o `archive` escreve. Encher a memória de detalhe morto é a forma mais rápida de fazer todo mundo parar de lê-la.

## O arquivamento

O `archive` não toca em `resources/`. Ele confere o portão de fechamento — log `concluída`, artefatos aprovados, todas as caixas marcadas, salvo a de tarefa que você aceitou não feita, e nenhuma pendência aberta —, **move** os artefatos da feature da raiz de `.spec/specs/` para `.spec/specs/archive/<NNN>-<slug>/`, escreve ali o README com a memória da feature, e propõe o que dela sobe para a memória do projeto. Não apaga nada.

Feature abandonada também se arquiva, com menos artefatos do que os cinco, desde que o README da pasta registre por que foi abandonada e que estágios nunca existiram. Abandono com rastro é legítimo; abandono silencioso não.

## Recuperação

A execução se recusa a começar se já houver rodada em curso — dois orquestradores na mesma feature corrompem o trabalho um do outro. Mas log em `Status: em execução` sem rodada viva é rodada **morta**, não rodada em curso: a skill mostra o log ao usuário, pede confirmação de que nada está rodando e, com o sim, fecha aquela linha como `interrompida` e retoma, pulando as tarefas já marcadas. Rastro de rodada anterior nunca se apaga — a retomada acrescenta uma linha na tabela de Rodadas.

Por isso o `executor` confere estado antes de agir: antes de criar, se já existe; antes de alterar, se já não está como deveria. Uma tarefa pode estar sendo reexecutada depois de uma interrupção, e rodar duas vezes não pode duplicar nada.

## A regra que quase todo mundo quebra

Durante a execução você vai descobrir que uma etapa estava errada. Quando o erro é do caminho — um arquivo, uma instrução, um comando — e o documento de cima diz o certo, a execução o contorna e deixa o rastro no log. Quando nenhum documento diz o certo, **pare e suba**: reabra o plano ou as tarefas, conserte lá e refaça o que disso depende — e, se o que não se sustenta é a decisão do PRD ou a spec, isso é feature nova, não remendo. Consertar direto no código "só desta vez" é o ponto exato em que SDD vira documentação morta — e aí você pagou o overhead sem receber o benefício.
