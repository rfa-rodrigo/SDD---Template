#!/usr/bin/env python3
"""Instalador do fluxo SDD.

Uso, de dentro da pasta do projeto:

    python3 instalar.py

ou, de qualquer lugar, informando a pasta:

    python3 instalar.py /caminho/do/projeto

Na primeira vez ele instala o método; se o método já está na pasta, ele oferece atualizar.
Só usa a biblioteca padrão do Python. Este arquivo é a fonte única do método: o texto das
skills, dos modelos, dos agentes e da trava está embutido aqui, e é daqui que ele sai.
"""
import os
import re
import shutil
import subprocess
import sys

VERSAO_MINIMA = (3, 8)

PASTAS = [
    ".claude/skills",
    ".claude/agents",
    ".claude/hooks",
    ".spec/specs/archive",
    ".spec/shared",
    ".spec/templates",
    "resources",
]
PASTA_CICLICA = "resources/archive"
SOBRAS = [".claude/skills/pdr", ".spec/templates/pdr.md"]
TRAVA = ".claude/hooks/sdd_trava.py"
ARTEFATO = re.compile(r"^(PRD|SPEC|PLAN|TASKS|EXEC)-\d+.*\.md$")
EM_EXECUCAO = re.compile(r"^\s*-\s*\*\*Status:\*\*[\s`*]*em execução", re.M | re.I)

# Arquivos do método. A instalação cria os que faltam; a atualização sobrescreve os que mudaram.
ARQUIVOS = {}

ARQUIVOS['.claude/skills/prd/SKILL.md'] = r'''---
name: prd
description: "Conduz a entrevista de decisão de produto e escreve o Product Requirements Document (PRD) da feature em `.spec/specs/`. Use SOMENTE quando o usuário invocar esta skill explicitamente. Nunca dispare porque uma decisão de produto surgiu na conversa, porque o usuário mencionou que precisa decidir algo, ou porque parece útil: o portão é o usuário invocar o comando."
---

**O que ela faz.** Conduz uma conversa com o usuário e, no fim, escreve um Product Requirements Document (PRD) — o documento que registra a decisão de produto que está sendo tomada: o que será feito e por quê. Ela não escreve código, não altera nada em `resources/`, e não produz nenhum artefato além do PRD.

**Quando dispara.** Só quando o usuário a invoca explicitamente. A `description` deve dizer isso com todas as letras, para o modelo não começar a entrevistar ninguém porque o assunto surgiu na conversa.

**Reabertura.** Se já existe PRD em `.spec/specs/`, há feature aberta, e só há uma por vez. Pergunte ao usuário se a invocação é correção desse PRD. Se não for, não abra outra feature: diga que a aberta precisa ser arquivada antes — pela `archive`, como abandonada se for o caso — e pare. Se for, a invocação é correção, não criação: não copie o modelo de novo nem peça outro número. Se a feature já tem log de execução, não reabra: há código escrito sobre esta decisão, e mudá-la agora é feature nova — diga isso ao usuário e pare; o caminho é fechar esta feature pela `archive`, como abandonada se for o caso, e abrir outra. Sem log, devolva o `Status` a `proposto`, aplique a correção que o usuário apontar, rode a revisão até zero bloqueantes e zero graves e peça a aprovação outra vez. A spec, o plano e o arquivo de tarefas que já existirem voltam a `rascunho`: foram escritos sobre o que mudou, e cada um se realinha reabrindo a sua etapa, na ordem do fluxo.

**A conversa.**

- Uma pergunta por mensagem. Nunca empilhe perguntas.
- Prefira alternativas fechadas quando o assunto permitir; pergunta aberta quando não permitir.
- Antes da primeira pergunta, leia o estado do projeto em `.spec/shared/` e o que houver em `resources/`. Não pergunte o que o repositório já responde.
- Leia `.spec/shared/` antes de qualquer outra coisa. O que está ali vale para todas as features — vocabulário, convenções, invariantes, limites, versões fixadas, caminhos já tentados e armadilhas conhecidas — e não se rediscute a cada rodada. Contradizer o que está lá é achado a reportar, não escolha a fazer.
- Investigue nesta ordem: que problema motiva a decisão, quem sente esse problema, o que já foi tentado, que restrições existem (prazo, técnica, gente, dinheiro), o que está fora de escopo, e como se saberá que a decisão foi acertada.
- Não trate resposta vaga como resposta. Se o usuário disser "precisa ser rápido", pergunte rápido em relação a quê e medido como.

**As alternativas.**

Depois de entender o problema, apresente de duas a três alternativas reais — cada uma com o que custa e o que entrega — e diga qual você recomenda e por quê. Alternativa que ninguém escolheria não conta: se só existe um caminho viável, diga isso, em vez de inventar duas opções de enfeite.

**O portão.**

Não escreva o PRD antes da aprovação. Apresente na conversa, em texto, o que vai ser registrado — decisão, alternativas descartadas, consequências — e espere um sim explícito. Concordar com um trecho não é aprovar o documento.

**A escrita.**

Recebido o sim: copie `.spec/templates/prd.md` para `.spec/specs/PRD-<NNN>-<slug>.md` e preencha a cópia. `<NNN>` é o ID da feature, sempre pergunte ao usuário. Antes de aceitar o número, liste `.spec/specs/` **e** `.spec/specs/archive/`: número de feature não se reaproveita, e a pasta de specs fica vazia depois de cada arquivamento — quem só olha ali não enxerga nenhuma feature já fechada. Se o número pedido aparecer em qualquer um dos dois, recuse e proponha o próximo livre. `<slug>` é a feature em três a cinco palavras, minúsculas, separadas por hífen. É ele que todos os artefatos seguintes e a pasta arquivada repetem, sem alteração — escolha pensando em quem vai procurar a feature depois. O modelo em `.spec/templates/` nunca é editado.

A seção Pedido original leva as palavras do usuário, copiadas da conversa sem resumir, sem corrigir e sem interpretar: o pedido que abriu a feature e cada resposta dele que fixou uma premissa, junto com a pergunta a que ela responde — um "sim" ou "a segunda" não diz nada a quem não viu a conversa. É contra ela que o `revisor-premissas` confere o PRD, e ele não vê a conversa. Na reabertura, acrescente ali o pedido de correção, também literal, sem apagar o que já estava.

Preencha todos os campos do modelo. Campo que você não consegue preencher é pergunta que faltou fazer: volte e pergunte, não escreva "a definir". Tabela ou seção do modelo sem o que registrar leva `nenhum` escrito, nunca o placeholder.

**Régua do conteúdo.**

- Contexto descreve as forças em jogo no momento da decisão, não a solução. Quem ler daqui a um ano precisa entender por que aquilo fazia sentido então.
- Decisão é uma frase afirmativa, no presente, dizendo o que será feito. "Avaliar se vale a pena" não é decisão.
- Toda alternativa descartada carrega o motivo da recusa. Sem motivo, ela não entra na tabela.
- Consequências incluem o que piora. PRD que só lista benefício não foi pensado, foi vendido.
- Gatilho de revisão é observável: uma data, um número que se cruza, uma premissa que pode cair.

**Antes de entregar.**

Releia o que escreveu procurando quatro defeitos: campo com placeholder ou "a definir"; seção que contradiz outra; frase que admite duas leituras; e decisão que na verdade são duas disfarçadas de uma. Corrija os três primeiros na hora. No quarto caso, pare e proponha ao usuário dois PRDs separados — duas features, uma de cada vez.

**A revisão.**

Escrito o arquivo e feita a autorrevisão, invoque os dois subagentes de revisão, informando a cada um o caminho do PRD e a etapa `PRD`: o `revisor`, que confere a adequação do conteúdo, e o `revisor-premissas`, que confere se o PRD respeita o pedido original do usuário e a memória do projeto. Eles leem o arquivo e as origens dele, procuram defeitos numa lista fechada e devolvem achados por severidade — corrigir não é função deles. A revisão é um laço, e ele só termina de um jeito: os dois devolvendo zero bloqueantes e zero graves sobre a mesma versão do arquivo. Corrija os bloqueantes e os graves e invoque os dois de novo — qualquer correção muda o arquivo, e revisão de versão anterior não vale para a atual. Cada volta é uma invocação nova; eles não lembram da anterior, e é isso que a faz valer. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço, e não altere o arquivo enquanto um deles estiver lendo.

A trava do projeto confere isso por código: ela registra o veredito de cada revisor junto com a versão do arquivo que ele leu, e nega a mudança de `Status` enquanto os dois não tiverem zero bloqueantes e zero graves na versão que está no arquivo.

Enquanto houver bloqueante ou grave, o artefato não é entregue: não peça a revisão do usuário e não promova o `Status`. Não adianta apresentar ao autor um artefato que se sabe estar com defeito.

Dois casos você não corrige sozinho, e nenhum deles encerra o laço com defeito dentro:

- **O achado depende de uma resposta do usuário.** Pergunte, corrija com a resposta e invoque os dois revisores de novo.
- **O achado voltou depois de corrigido.** Não repita a mesma correção: mostre ao usuário o achado e o que você tentou, corrija como ele decidir e invoque os dois revisores de novo. Revisor só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado.

Observação não entra no laço: você apresenta e o usuário decide.

Com zero bloqueantes e zero graves, informe o caminho do arquivo, quantas voltas houve, o que cada revisor apontou e o que foi corrigido em cada uma, e peça a revisão do usuário.

**A aprovação.**

O PRD nasce `proposto` e é a spec que exige `aceito`. Quem promove é você, e só depois de o usuário aprovar em palavras: mude o `Status` para `aceito`, ou para `rejeitado` se ele recusar — PRD `rejeitado` não segue adiante: ou é reaberto e corrigido, ou a feature é arquivada como abandonada. Nunca promova por conta própria, nunca trate silêncio como aprovação, e nunca deixe o arquivo em `proposto` depois de um sim — é esse campo, e não a memória da conversa, que a etapa seguinte lê. Se, em vez de aprovar, o usuário pedir mudança, faça a mudança e rode a revisão de novo, até zero bloqueantes e zero graves, antes de pedir a aprovação outra vez.
'''

ARQUIVOS['.claude/skills/spec/SKILL.md'] = r'''---
name: spec
description: "Produz a especificação técnica (SPEC) de uma feature a partir de um PRD com Status aceito, pesquisando a internet e provando viabilidade antes de propor. Use SOMENTE quando o usuário invocar esta skill explicitamente, passando o ID da feature. Nunca dispare por conta própria depois de um PRD aprovado."
---

**O que ela faz.** Parte de um PRD aprovado e produz a especificação técnica da funcionalidade: entradas, saídas, comportamento esperado e critérios de aceitação objetivos. O PRD decidiu o quê e por quê; a spec fixa o como, com rigor suficiente para que quem for implementar não precise decidir nada sozinho. Ela não escreve código e não altera `resources/`.

**Quando dispara.** Só quando o usuário a invoca explicitamente, passando o número do PRD de origem. A `description` deve dizer isso.

**Reabertura.** Se já existe SPEC desta feature em `.spec/specs/`, a invocação é correção, não criação: não copie o modelo de novo. Se a feature já tem log de execução, não reabra: há código escrito sobre esta spec, e mudá-la agora é feature nova — diga isso ao usuário e pare; o caminho é fechar esta feature pela `archive`, como abandonada se for o caso, e abrir outra. Sem log, devolva o `Status` a `rascunho`, aplique a correção — a que o usuário apontar, ou a que o PRD corrigido exigir —, rode a revisão até zero bloqueantes e zero graves e peça a aprovação outra vez. O plano e o arquivo de tarefas que já existirem voltam a `rascunho`: foram escritos sobre o que mudou, e cada um se realinha reabrindo a sua etapa, na ordem do fluxo.

**Entrada.**

Leia `.spec/shared/` antes de qualquer outra coisa. O que está ali vale para todas as features — vocabulário, convenções, invariantes, limites, versões fixadas, caminhos já tentados e armadilhas conhecidas — e não se rediscute a cada rodada. Contradizer o que está lá é achado a reportar, não escolha a fazer.

Leia o PRD informado em `.spec/specs/`. Se ele não estiver com `Status: aceito`, pare e diga por quê — não se especifica em cima de decisão que ainda não foi tomada. Leia também `resources/` para saber o que já existe: linguagem, versões, bibliotecas em uso, convenções. A spec tem que caber no projeto real, não num projeto ideal.

**A pesquisa.**

Esta etapa pesquisa a internet antes de propor qualquer coisa, e pesquisa amplo: repositórios, bibliotecas, documentação oficial, notas de versão, artigos, discussões de issue, comparações. O objetivo é achar solução que já existe e funciona, em vez de projetar do zero o que alguém já resolveu.

Regras da pesquisa:

- Pesquise antes de propor, nunca depois para justificar o que já escolheu.
- Abra a fonte. Não cite repositório, biblioteca ou API que você só viu no resultado de busca.
- Confira data e versão. Biblioteca abandonada, API removida e tutorial de cinco anos atrás são armadilhas comuns aqui: registre a versão que você conferiu e a data em que conferiu.
- Confira a licença de tudo que virar dependência.
- Confira compatibilidade com o que já está em `resources/` — versão de linguagem, runtime, dependências que já existem e podem conflitar.
- Verifique se a solução já é consolidada ou se ainda é incerta.
- Registre o que encontrou. Toda fonte que sustentou uma escolha entra na seção Referências da spec, com o que foi tirado dela e a data de consulta. Fonte que você leu e descartou também vale registrar quando o descarte foi informativo.

**A prova de viabilidade.**

Antes de propor uma abordagem, tenha certeza de que ela é executável. Para cada abordagem, liste o que precisa ser verdade para ela funcionar — a biblioteca faz mesmo isso, a API expõe mesmo esse campo, o limite de requisição comporta o volume, a licença permite o uso, a versão instalada suporta a chamada — e confirme cada item numa fonte que você abriu.

O que você não conseguir confirmar não vira premissa silenciosa: ou vira risco declarado, com o gatilho que o resolve, ou derruba a abordagem. Abordagem que depende de algo não confirmado não é apresentada como viável.

**A conversa.**

- Uma pergunta por mensagem. Nunca empilhe perguntas.
- Não pergunte o que o PRD, o `resources/` ou a pesquisa já respondem.
- Investigue o que a spec precisa e o PRD não fixa: volume e frequência esperados, formato exato das entradas e saídas, o que acontece em cada erro, o que é aceitável degradar, o que não pode quebrar de jeito nenhum.
- Traduza resposta vaga em número ou em condição observável antes de seguir. "Tem que aguentar bastante acesso" não é requisito; "mil requisições por minuto, com resposta abaixo de 300 ms no percentil 95" é.

**As abordagens.**

Apresente de duas a três abordagens viáveis — viáveis no sentido acima, cada uma com a prova feita. Para cada uma: como funciona, o que ela custa (dependências, complexidade, manutenção), o que ela entrega, e o que ela impede no futuro. Diga qual você recomenda e por quê. Se a pesquisa mostrou que só existe um caminho executável, diga isso e mostre por que os outros caíram.

**O portão.**

Não escreva a spec antes da aprovação. Apresente na conversa a abordagem recomendada, as entradas e saídas principais e os critérios de aceitação, e espere um sim explícito.

**A escrita.**

Recebido o sim: copie `.spec/templates/spec.md` para `.spec/specs/SPEC-<NNN>-<slug>.md` e preencha a cópia. Tanto o `<NNN>` quanto o `<slug>` encontram-se no PRD, se precisar, leia-o — o slug não se reescreve aqui. Tabela ou seção do modelo sem o que registrar leva `nenhum` escrito, nunca o placeholder.

**Régua do conteúdo.**

- Toda entrada tem nome, tipo, origem, se é obrigatória, a validação que sofre e o que acontece quando ela chega inválida. Entrada sem o caso inválido está pela metade.
- Toda saída tem nome, tipo, destino, formato e quando é produzida.
- O comportamento esperado é descrito do lado de fora: o que se observa, não o que acontece internamente. Inclui o fluxo principal, um caso de erro por condição que pode falhar, e os invariantes que precisam valer em qualquer execução.
- Todo critério de aceitação é objetivo: traz como verificar e qual resultado torna o critério satisfeito. "Rápido", "estável", "intuitivo", "funciona bem" não são critérios. Critério que você não sabe verificar é requisito mal definido — volte e feche com o usuário.
- Nenhum critério de aceitação existe sem entrada, saída ou comportamento que o sustente, e nada que o PRD decidiu fica sem cobertura na spec.
- Lista fechada é lista fechada: nada de "etc.", "entre outros", "e assim por diante".

**Antes de entregar.**

Releia procurando: campo com placeholder; critério subjetivo; entrada sem caso inválido; afirmação técnica sem linha na tabela de viabilidade; contradição entre o comportamento e os critérios; e escopo que cresceu além do PRD. Corrija na hora. Se a spec passou a cobrir decisão que o PRD não tomou, pare e diga ao usuário — isso é PRD novo, não spec maior.

**A revisão.**

Escrita a spec e feita a autorrevisão, invoque os dois subagentes de revisão, informando a cada um o caminho do arquivo e a etapa `SPEC`: o `revisor`, que confere a adequação do conteúdo, e o `revisor-premissas`, que confere se a spec respeita o PRD e a memória do projeto. Eles leem o arquivo e as origens dele, procuram defeitos numa lista fechada e devolvem achados por severidade — corrigir não é função deles. A revisão é um laço, e ele só termina de um jeito: os dois devolvendo zero bloqueantes e zero graves sobre a mesma versão do arquivo. Corrija os bloqueantes e os graves e invoque os dois de novo — qualquer correção muda o arquivo, e revisão de versão anterior não vale para a atual. Cada volta é uma invocação nova; eles não lembram da anterior, e é isso que a faz valer. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço, e não altere o arquivo enquanto um deles estiver lendo.

A trava do projeto confere isso por código: ela registra o veredito de cada revisor junto com a versão do arquivo que ele leu, e nega a mudança de `Status` enquanto os dois não tiverem zero bloqueantes e zero graves na versão que está no arquivo.

Enquanto houver bloqueante ou grave, o artefato não é entregue: não peça a revisão do usuário e não promova o `Status`. Não adianta apresentar ao autor um artefato que se sabe estar com defeito.

Três casos você não corrige sozinho, e nenhum deles encerra o laço com defeito dentro:

- **O achado depende de uma resposta do usuário.** Pergunte, corrija com a resposta e invoque os dois revisores de novo.
- **O achado voltou depois de corrigido.** Não repita a mesma correção: mostre ao usuário o achado e o que você tentou, corrija como ele decidir e invoque os dois revisores de novo. Revisor só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado.
- **O achado nasce no artefato de origem.** Ele se conserta lá, e você não edita artefato já aprovado. A etapa fica bloqueada: deixe este arquivo em `rascunho`, não peça aprovação, e diga ao usuário qual artefato de origem, qual seção e qual defeito. Corrigida a origem, a etapa é invocada de novo, retoma este mesmo arquivo e a auditoria recomeça do zero.

Observação não entra no laço: você apresenta e o usuário decide.

Com zero bloqueantes e zero graves, informe o caminho do arquivo, quantas voltas houve, o que cada revisor apontou e o que foi corrigido em cada uma, e peça a revisão do usuário.

**A aprovação.**

A spec nasce `rascunho` e o plano exige `aprovada`. Depois de o usuário aprovar em palavras, mude o `Status` para `aprovada`. Nunca promova por conta própria nem trate silêncio como aprovação. Se, em vez de aprovar, o usuário pedir mudança, faça a mudança e rode a revisão de novo, até zero bloqueantes e zero graves, antes de pedir a aprovação outra vez.
'''

ARQUIVOS['.claude/skills/plan/SKILL.md'] = r'''---
name: plan
description: "Cruza uma SPEC aprovada com o código em `resources/` e escreve o plano de engenharia (PLAN): mapa de arquivos, dependências, efeitos colaterais, etapas, ondas e caminho crítico. Use SOMENTE quando o usuário invocar esta skill explicitamente, passando o ID da feature. Nunca dispare por conta própria depois de uma spec aprovada."
---

**O que ela faz.** Cruza uma spec aprovada com o código que existe em `resources/` e produz a estratégia de engenharia: que arquivos serão criados, alterados ou removidos; que dependências serão instaladas; que efeitos colaterais a mudança provoca na arquitetura; e quais etapas precisam ser feitas, em que ordem, quais dependem de quais e quais podem correr juntas. Ela não escreve código e não altera `resources/`.

**Quando dispara.** Só quando o usuário a invoca explicitamente, passando o ID da feature. A `description` deve dizer isso.

**Reabertura.** Se já existe PLAN desta feature em `.spec/specs/`, a invocação é correção, não criação: não copie o modelo de novo. Se a feature tem log de execução com `Status: em execução`, não reabra: feche a rodada pela `execute` primeiro. Com log `interrompida` ou `concluída`, reabra, mas o que já foi executado não se reescreve: leia o arquivo de tarefas, e etapa realizada por tarefa já marcada fica como está — a correção entra como etapa nova. Devolva o `Status` a `rascunho`, aplique a correção — a que o usuário apontar, ou a que a spec corrigida exigir —, rode a revisão até zero bloqueantes e zero graves e peça a aprovação outra vez. O arquivo de tarefas, se já existir, volta a `rascunho`: foi escrito sobre o que mudou, e se realinha reabrindo a etapa das tarefas.

**Entrada.**

Leia `.spec/shared/` antes de qualquer outra coisa. O que está ali vale para todas as features — vocabulário, convenções, invariantes, limites, versões fixadas, caminhos já tentados e armadilhas conhecidas — e não se rediscute a cada rodada. Contradizer o que está lá é achado a reportar, não escolha a fazer.

Leia a spec da feature em `.spec/specs/`. Se ela não estiver com `Status: aprovada`, pare e diga por quê. Leia também o PRD de origem, para não replanejar o que já foi decidido.

**O levantamento.**

Planejar aqui é ler o código, não imaginá-lo. Antes de escrever qualquer etapa:

- Localize em `resources/` cada ponto que a spec toca e abra os arquivos. "Provavelmente está em" não é levantamento.
- Para cada arquivo que será alterado ou removido, levante o raio de alcance: quem o importa, quem o chama, que testes o cobrem, que contrato público muda. Esse conjunto é o efeito colateral, e ele se descobre com busca no código — não é estimativa.
- Levante as dependências a instalar com nome, versão, licença, gerenciador e o comando exato, e confira conflito com o que já está instalado.
- Se a spec pede algo que o código atual impede, isso é achado: reporte ao usuário antes de planejar por cima.

**A conversa.**

Esta etapa não entrevista ninguém. Ela lê, levanta e planeja. Mas na dúvida, pergunte — sempre, e antes de escrever, não depois.

Conta como dúvida: existem dois lugares plausíveis para a mesma mudança; a convenção do projeto é ambígua ou tem exceções; a spec admite duas implementações com consequências diferentes; não dá para saber, lendo o repositório, se alguém de fora depende do contrato que vai mudar; a ordem entre duas etapas não é óbvia.

O motivo de perguntar em vez de adivinhar é econômico: erro de sequenciamento não aparece no plano, aparece na execução, que é o lugar mais caro de consertar. Uma pergunta custa uma mensagem; um plano com ordem errada custa etapas refeitas.

**As etapas.**

- Cada etapa é uma unidade com começo e fim observáveis e uma verificação própria — o comando ou a observação que prova que ela funcionou, com o resultado que a aprova.
- Etapa cuja verificação você não sabe nomear está grande demais ou mal definida. Quebre.
- A verificação exercita o que a etapa entrega, não só o arquivo existir ou compilar. Etapa que cria lógica e verifica só sintaxe tem verificação que não verifica: o defeito aparece na etapa seguinte, ou nunca.
- Etapa entrega uma coisa. "E" ligando dois trabalhos que se verificam separadamente são duas etapas.
- Cada etapa declara: o que faz, os arquivos exatos, os recursos que usa — banco, porta, serviço, variável de ambiente —, a verificação, de que etapas depende, com quais pode correr em paralelo, que critérios da spec atende, e como se desfaz.
- Ordem lógica significa que nada depende do que ainda não existe. Percorra o grafo e confirme: para toda etapa, tudo de que ela precisa foi produzido antes.
- O grafo não tem ciclo. Duas etapas que dependem uma da outra são um recorte errado — refaça o recorte, não invente uma ordem.

**Paralelismo.**

Paralelismo se deriva das dependências, não do desejo. Duas etapas correm juntas quando nenhuma depende da outra, nenhuma escreve no arquivo em que a outra escreve, e nenhuma usa o recurso que a outra usa — banco, porta, serviço em execução, variável de ambiente, diretório temporário fixo. Escrita no mesmo arquivo é dependência, mesmo quando não há dependência lógica, e uso do mesmo recurso também: declare a ordem entre as duas etapas. E o que o comando de verificação escreve — lockfile, cache, `dist/`, cobertura — conta como escrita da etapa: é assim que se descobre que rodar `install` em paralelo nunca foi paralelo.

Esse é o mesmo critério que define um bloco de tarefas. Onda frouxa aqui vira bloco errado lá, e bloco errado quebra a execução.

Agrupe as etapas em ondas: a onda 1 são as etapas sem dependência; a onda N são as etapas cujas dependências foram todas satisfeitas até a onda anterior. Dentro de uma onda, tudo corre junto.

Nomeie o caminho crítico: a cadeia mais longa de etapas dependentes. É ela que define o piso do prazo — encurtar etapa fora dela não adianta nada.

**Cobertura.**

Nos dois sentidos: todo critério de aceitação da spec é atendido por pelo menos uma etapa, e toda etapa serve a pelo menos um critério — ou a uma etapa que sirva. Etapa que não serve a nada sai do plano.

**Reversão.**

Toda etapa que mexe em estado difícil de desfazer — migração, dado existente, contrato já publicado, configuração de ambiente — diz como se desfaz. A volta se planeja agora, no desenho, não quando quebrar.

**O portão.**

Antes de escrever o arquivo, apresente na conversa só a lista de etapas com suas dependências e as ondas, e espere um sim. É a decomposição que precisa ser conferida, não a prosa — um sim basta.

**A escrita.**

Recebido o sim: copie `.spec/templates/plan.md` para `.spec/specs/PLAN-<NNN>-<slug>.md` e preencha a cópia. Tanto o `<NNN>` quanto o `<slug>` encontram-se no PRD, se precisar, leia-o. Tabela ou seção do modelo sem o que registrar leva `nenhum` escrito, nunca o placeholder.

**Antes de entregar.**

Releia procurando: etapa sem verificação observável; ciclo no grafo; etapa que usa o que só existe depois; paralelismo declarado entre etapas que escrevem no mesmo arquivo; critério da spec sem etapa; arquivo citado numa etapa e ausente do mapa; mudança irreversível sem volta. Corrija na hora.

**A revisão.**

Escrito o plano e feita a autorrevisão, invoque os dois subagentes de revisão, informando a cada um o caminho do arquivo e a etapa `PLAN`: o `revisor`, que confere a adequação do conteúdo, e o `revisor-premissas`, que confere se o plano respeita o PRD, a spec e a memória do projeto. Eles leem o arquivo e as origens dele, procuram defeitos numa lista fechada e devolvem achados por severidade — corrigir não é função deles. A revisão é um laço, e ele só termina de um jeito: os dois devolvendo zero bloqueantes e zero graves sobre a mesma versão do arquivo. Corrija os bloqueantes e os graves e invoque os dois de novo — qualquer correção muda o arquivo, e revisão de versão anterior não vale para a atual. Cada volta é uma invocação nova; eles não lembram da anterior, e é isso que a faz valer. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço, e não altere o arquivo enquanto um deles estiver lendo.

A trava do projeto confere isso por código: ela registra o veredito de cada revisor junto com a versão do arquivo que ele leu, e nega a mudança de `Status` enquanto os dois não tiverem zero bloqueantes e zero graves na versão que está no arquivo.

Enquanto houver bloqueante ou grave, o artefato não é entregue: não peça a revisão do usuário e não promova o `Status`. Não adianta apresentar ao autor um artefato que se sabe estar com defeito.

Três casos você não corrige sozinho, e nenhum deles encerra o laço com defeito dentro:

- **O achado depende de uma resposta do usuário.** Pergunte, corrija com a resposta e invoque os dois revisores de novo.
- **O achado voltou depois de corrigido.** Não repita a mesma correção: mostre ao usuário o achado e o que você tentou, corrija como ele decidir e invoque os dois revisores de novo. Revisor só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado.
- **O achado nasce no artefato de origem.** Ele se conserta lá, e você não edita artefato já aprovado. A etapa fica bloqueada: deixe este arquivo em `rascunho`, não peça aprovação, e diga ao usuário qual artefato de origem, qual seção e qual defeito. Corrigida a origem, a etapa é invocada de novo, retoma este mesmo arquivo e a auditoria recomeça do zero.

Observação não entra no laço: você apresenta e o usuário decide.

Com zero bloqueantes e zero graves, informe o caminho do arquivo, quantas voltas houve, o que cada revisor apontou e o que foi corrigido em cada uma, e peça a revisão do usuário.

**A aprovação.**

O plano nasce `rascunho` e as tarefas exigem `aprovado`. Depois de o usuário aprovar em palavras, mude o `Status` para `aprovado`. Nunca promova por conta própria nem trate silêncio como aprovação. Se, em vez de aprovar, o usuário pedir mudança, faça a mudança e rode a revisão de novo, até zero bloqueantes e zero graves, antes de pedir a aprovação outra vez.
'''

ARQUIVOS['.claude/skills/tasks/SKILL.md'] = r'''---
name: tasks
description: "Traduz um PLAN aprovado numa lista de tarefas atômicas com checkbox (TASKS), cada uma isolada e executável por um agente que não viu mais nada. Use SOMENTE quando o usuário invocar esta skill explicitamente, passando o ID da feature. Nunca dispare por conta própria depois de um plano aprovado."
---

**O que ela faz.** Traduz um plano aprovado numa lista cirúrgica de tarefas atômicas, encadeadas e marcáveis. Cada tarefa é uma instrução isolada de execução: quem for executá-la recebe o texto daquela tarefa e nada mais. Ela não escreve código e não altera `resources/`.

**Não gere uma skill por tarefa.** A entrada da tarefa já é o prompt do executor; uma skill em cima dela seria uma segunda descrição do mesmo trabalho, que diverge com o tempo e polui `.claude/skills/` com arquivos de uso único disputando atenção com os permanentes. O isolamento vem do subagente, não do arquivo. Skill só se justifica para procedimento que se repete entre tarefas e entre features — e essa é permanente, escrita uma vez, referenciada pelas tarefas. Caso seja necessária a criação de uma skill, coloque isso como tarefa.

**Quando dispara.** Só quando o usuário a invoca explicitamente, passando o ID da feature. A `description` deve dizer isso.

**Reabertura.** Se já existe TASKS desta feature em `.spec/specs/`, a invocação é correção, não criação: não copie o modelo de novo. Se a feature tem log de execução com `Status: em execução`, não reabra: feche a rodada pela `execute` primeiro. Com log `interrompida` ou `concluída`, reabra, mas o que já foi executado não se reescreve: tarefa marcada `- [x]` não se edita nem se desmarca, e a correção altera tarefa ainda não marcada ou entra como tarefa nova, com o próximo número de tarefa, em bloco novo, com o próximo número de bloco. O bloco novo entra no arquivo e no Mapa de execução antes dos blocos que dependem dele, ou ao final se nenhum depende: a ordem de execução é a ordem das linhas do mapa, não o número do bloco. As caixas marcadas ficam marcadas, e a linha de Progresso mantém as concluídas e atualiza o total. Registre no campo `Aprovado por` a data e a hora da reabertura: é por ela que a auditoria da execução sabe quais rodadas vieram antes. Devolva o `Status` a `rascunho`, aplique a correção — a que o usuário apontar, ou a que o plano corrigido exigir —, rode a revisão até zero bloqueantes e zero graves e peça a aprovação outra vez.

**Entrada.**

Leia o plano da feature em `.spec/specs/`. Se ele não estiver com `Status: aprovado`, pare e diga por quê. Leia a spec, para os critérios de aceitação, e o código em `resources/`, para os caminhos exatos — a tarefa cita caminho que existe, não caminho que deveria existir. Leia também o PRD da feature: é dele que vêm o `<NNN>` e o `<slug>`.

**A tradução.**

Cada etapa do plano vira uma ou mais tarefas, e nenhuma tarefa nasce fora do plano. Se algo necessário não está lá, o plano é que está incompleto: pare e diga, não conserte por conta própria. A ordem das tarefas respeita o grafo do plano, e as ondas do plano viram blocos de tarefas.

Um bloco é o conjunto de tarefas que podem correr ao mesmo tempo. É essa a propriedade que o define — não o tema, não o tamanho.

Uma onda do plano pode virar mais de um bloco: se as tarefas dela colidem em arquivo ou em recurso, quebre a onda em quantos blocos forem necessários até a propriedade valer. Bloco a mais custa tempo; bloco errado quebra a execução.

**O tamanho.**

Atômico não é minúsculo — é indivisível sem perder valor. A régua: a tarefa entrega uma mudança que se verifica sozinha e caberia num commit. Se a verificação precisa de dois resultados para aprovar, são duas tarefas. Se oito tarefas só valem juntas e nenhuma delas deixa o sistema num estado verificável, era uma tarefa só.

A outra régua é o contexto: a tarefa, somada aos arquivos que ela manda abrir, tem que caber no contexto de um agente que começa do zero. Se para entender o que fazer ele precisa ler meia dúzia de arquivos grandes, ou a tarefa está mal recortada ou falta instrução nela.

**A régua da autonomia.**

Escreva cada tarefa para um executor que não viu o PRD, não viu a spec, não viu o plano e não viu esta conversa. É a régua que sustenta todas as outras:

- Caminho exato e completo. Nunca "o arquivo de configuração", "o módulo de autenticação".
- Comando literal, copiável e colável. Nunca "rode os testes", "valide o resultado".
- Interface que a tarefa cria ou altera vem com nome e tipo concretos, escritos ali.
- Zero placeholder, zero "conforme necessário", "se aplicável", "ajuste ao projeto".
- Tarefa que exige uma decisão não está pronta. Decidir é do plano; executar é da tarefa.
- Tarefa que só se entende depois de ler o plano está mal escrita, mesmo que o plano esteja certo.

**O encadeamento.**

Quem executa não vai reconstruir o grafo: vai ler o que você declarou e conferir. Então declare de forma redundante e literal, para que erro apareça como contradição em vez de passar batido.

Cada tarefa declara de que tarefas depende e com quais pode correr em paralelo. Numeração contínua `T1`, `T2`, ... , sem buraco e sem reaproveitamento.

Seis regras fecham a corrente:

- **"Arquivos" lista só o que a tarefa escreve.** Arquivo que ela apenas lê fica no "O que fazer". É por essa lista que a execução detecta colisão entre tarefas paralelas — poluí-la com leitura cega a checagem.
- **"Depende de" e "Paralelizável com" não se cruzam.** Nenhuma tarefa aparece nos dois campos da mesma tarefa, e os dois campos concordam com o bloco. A redundância é proposital: é ela que torna o erro visível.
- **Tarefas no mesmo bloco não se cruzam nem se sobrepõem.** Só entram juntas tarefas sem dependência entre si, direta ou por cadeia, e sem nenhum arquivo em comum em "Arquivos".
- **Caminho é arquivo, nunca pasta nem padrão.** "Arquivos" lista caminhos de arquivo, um a um. Pasta, curinga ou "todos os arquivos de" cegam a comparação: duas tarefas parecem disjuntas e escrevem no mesmo lugar. Tarefa que precisa escrever ou remover uma pasta inteira lista os arquivos; se não dá para listar, declara a pasta, não é paralelizável com ninguém e fica sozinha no bloco.
- **A verificação também escreve.** Comando de teste, build, instalação, formatação ou geração de código quase sempre escreve fora dos arquivos da tarefa: lockfile, cache, `dist/`, cobertura, `__pycache__`, migração. Levante o que o comando escreve e inclua em "Arquivos" como qualquer outra escrita. Duas tarefas cujas verificações escrevem no mesmo lugar não vão para o mesmo bloco — e é assim que se descobre que rodar `install` em paralelo nunca foi paralelo.
- **Recurso que não é arquivo colide igual.** Banco de dados, porta, serviço em execução, variável de ambiente, credencial de uso exclusivo, diretório temporário fixo. Declare no campo "Recursos". Duas tarefas que usam o mesmo recurso não correm juntas, mesmo sem compartilhar um único caminho.

Feche o arquivo com o Mapa de execução: uma linha por bloco, com as tarefas do bloco, de que bloco ele depende, todos os arquivos escritos ali e todos os recursos usados. Arquivo repetido em duas tarefas do mesmo bloco é erro de recorte, não detalhe. É esse mapa que a execução usa para conferir o paralelismo antes de despachar qualquer coisa, e a ordem das linhas dele é a ordem de execução dos blocos.

**Os checkboxes.**

Cada tarefa começa com `- [ ]`. Quem executa marca `- [x]` assim que a verificação daquela tarefa passar, no próprio arquivo, uma por uma — nunca em lote no fim. Tarefa cuja verificação não rodou, ou rodou e falhou, não é marcada.

O arquivo é o estado da execução: quem retomar a feature semanas depois descobre onde ela parou lendo só ele. Mantenha também a linha de Progresso coerente com as caixas marcadas.

**A conversa.**

Esta etapa não entrevista. Mas na dúvida, pergunte antes de escrever. Conta como dúvida: o plano cita caminho que não existe em `resources/` e nenhuma etapa anterior cria; a mesma mudança caberia em dois arquivos e o plano não escolheu; o comando de verificação depende de ferramenta que você não confirmou instalada.

**O portão.**

Antes de escrever o arquivo, apresente só a lista numerada dos títulos das tarefas, com as dependências e os blocos, e espere um sim. O que precisa ser conferido é o recorte.

No mesmo momento, pergunte como ele quer executar: em série, uma tarefa por vez, ou em paralelo dentro dos blocos. Pergunte sempre, mesmo quando o paralelismo for óbvio, e nunca trate silêncio como liberação — sem um sim explícito, o campo fica em `não`.

**A escrita.**

Recebido o sim: copie `.spec/templates/tasks.md` para `.spec/specs/TASKS-<NNN>-<slug>.md` e preencha a cópia. Tanto o `<NNN>` quanto o `<slug>` encontram-se no PRD, se precisar, leia-o. Preencha o campo `Paralelismo` com a resposta do usuário — `não` se ele não liberou em palavras; se liberou, registre no campo `Aprovado por` quem liberou e quando. Entregue todas as caixas desmarcadas. Tabela ou seção do modelo sem o que registrar leva `nenhum` escrito, nunca o placeholder.

**Antes de entregar.**

Releia procurando: tarefa que deixa decisão para o executor; caminho inexato; comando que não dá para copiar e rodar; verificação sem resultado esperado; dependência apontando para tarefa de bloco posterior no mapa; etapa do plano que ficou sem tarefa; caixa marcada sem execução que a registre. Corrija na hora.

Depois percorra bloco a bloco e confira as três, uma de cada vez: nenhuma tarefa do bloco aparece no "Depende de" de outra do mesmo bloco, direta ou por cadeia; nenhum arquivo aparece em duas tarefas do bloco; nenhum recurso aparece em duas. Falhando qualquer uma, quebre o bloco antes de entregar — é a última vez que isso sai barato.

**A revisão.**

Escrita a lista e feita a autorrevisão, invoque os dois subagentes de revisão, informando a cada um o caminho do arquivo e a etapa `TASKS`: o `revisor`, que confere a adequação do conteúdo, e o `revisor-premissas`, que confere se as tarefas respeitam o PRD, a spec e o plano. Eles leem o arquivo e as origens dele, procuram defeitos numa lista fechada e devolvem achados por severidade — corrigir não é função deles. A revisão é um laço, e ele só termina de um jeito: os dois devolvendo zero bloqueantes e zero graves sobre a mesma versão do arquivo. Corrija os bloqueantes e os graves e invoque os dois de novo — qualquer correção muda o arquivo, e revisão de versão anterior não vale para a atual. Cada volta é uma invocação nova; eles não lembram da anterior, e é isso que a faz valer. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço, e não altere o arquivo enquanto um deles estiver lendo.

A trava do projeto confere isso por código: ela registra o veredito de cada revisor junto com a versão do arquivo que ele leu, e nega a mudança de `Status` enquanto os dois não tiverem zero bloqueantes e zero graves na versão que está no arquivo.

Enquanto houver bloqueante ou grave, o artefato não é entregue: não peça a revisão do usuário e não promova o `Status`. Não adianta apresentar ao autor um artefato que se sabe estar com defeito.

Três casos você não corrige sozinho, e nenhum deles encerra o laço com defeito dentro:

- **O achado depende de uma resposta do usuário.** Pergunte, corrija com a resposta e invoque os dois revisores de novo.
- **O achado voltou depois de corrigido.** Não repita a mesma correção: mostre ao usuário o achado e o que você tentou, corrija como ele decidir e invoque os dois revisores de novo. Revisor só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado.
- **O achado nasce no artefato de origem.** Ele se conserta lá, e você não edita artefato já aprovado. A etapa fica bloqueada: deixe este arquivo em `rascunho`, não peça aprovação, e diga ao usuário qual artefato de origem, qual seção e qual defeito. Corrigida a origem, a etapa é invocada de novo, retoma este mesmo arquivo e a auditoria recomeça do zero.

Observação não entra no laço: você apresenta e o usuário decide.

Com zero bloqueantes e zero graves, informe o caminho do arquivo, quantas voltas houve, o que cada revisor apontou e o que foi corrigido em cada uma, e peça a revisão do usuário.

**A aprovação.**

O arquivo de tarefas nasce `rascunho` e a execução exige `aprovado`. Ao pedir a aprovação, liste à parte todo comando destrutivo que as tarefas trazem — apagar arquivo ou diretório, sobrescrever em massa, migração de dados, limpeza de banco, publicação — e todo gasto que elas fazem em serviço pago, ou diga que não há nenhum: aprovar o arquivo é autorizar cada um deles, e a execução não pergunta de novo. Depois de o usuário aprovar em palavras, mude o `Status` para `aprovado`. Nunca promova por conta própria nem trate silêncio como aprovação. Se, em vez de aprovar, o usuário pedir mudança, faça a mudança e rode a revisão de novo, até zero bloqueantes e zero graves, antes de pedir a aprovação outra vez.
'''

ARQUIVOS['.claude/skills/execute/SKILL.md'] = r'''---
name: execute
description: "Executa a lista de tarefas de uma feature despachando um subagente executor por tarefa, confere contaminação por inventário e escreve o log EXEC. Esta skill escreve código em `resources/`. Use SOMENTE quando o usuário invocar esta skill explicitamente, passando o ID da feature. Nunca dispare porque o assunto surgiu, porque as tarefas foram aprovadas, ou porque o usuário comentou que quer executar."
---

**O que ela faz.** Executa a lista de tarefas de uma feature, respeitando os blocos e o paralelismo declarados, e escreve o log da execução. É a única etapa do fluxo que altera `resources/`.

**O objetivo.** A rodada existe para entregar a feature como o PRD e a spec a decidiram. O plano e as tarefas são o caminho até lá, e você tem os quatro documentos e a memória do projeto: o que eles respondem não se pergunta. Durante a rodada você não pergunta nada ao usuário — nesta skill, isso prevalece sobre as diretrizes gerais do `CLAUDE.md` de perguntar na dúvida e de parar depois de duas falhas. Pergunta cuja resposta não muda a entrega não se faz nunca; o que muda a entrega e a documentação não responde espera o fim da rodada e vai a ele de uma vez só. Ao aprovar o arquivo de tarefas, o usuário autorizou a execução do que está escrito nele. As únicas perguntas desta skill ficam fora da rodada: a confirmação da rodada morta, antes de começar, e o lote de pendências, depois de terminar ou no começo de uma retomada.

**Quando dispara.** Só quando o usuário a invoca explicitamente, passando o ID da feature. Nunca porque o assunto surgiu na conversa, nunca porque o usuário comentou que quer executar. A `description` precisa dizer isso com todas as letras: esta skill escreve código, e o portão é o usuário digitar o comando.

**Entrada.**

Leia o arquivo de tarefas da feature em `.spec/specs/`. Se ele não estiver com `Status: aprovado`, pare e diga por quê — salvo na rodada morta, tratada em Retomada. Tarefas já marcadas com `- [x]` não são reexecutadas, salvo a que a revisão da rodada mandar redespachar. Leia também o PRD da feature: é dele que vêm o `<NNN>` e o `<slug>` que nomeiam o log e o arquivo de inventário. Leia ainda a spec e o plano da feature e `.spec/shared/memory.md`: é com eles que você resolve o que parar no caminho.

Recuse-se a começar se já houver rodada em curso para esta feature — arquivo de tarefas com `Status: em execução`, ou log `EXEC` da feature com `Status: em execução`. Dois orquestradores na mesma feature marcam o mesmo arquivo e escrevem o mesmo log; o segundo corrompe o trabalho do primeiro. Marque `em execução` ao começar e devolva o status ao terminar ou ao interromper. A exceção é a rodada morta, tratada em Retomada.

Antes de tocar em qualquer coisa, registre o inventário de `resources/`: todo caminho de arquivo com seu tamanho e data de modificação. Salve a saída em `.spec/specs/EXEC-<NNN>-<slug>.inventario-r<N>.txt`, onde `<N>` é o número da rodada, e anote o caminho na seção Inventário inicial do log — uma linha por rodada. O log guarda o ponteiro, o arquivo guarda a prova. É esse inventário que prova o que mudou — dentro de `resources/`, e só. Escrita fora dali, em diretório temporário, banco ou serviço, não aparece em nenhuma conferência de contaminação: o que a registra é a declaração de `Recursos` da tarefa e o relatório do executor. Saber o que a prova não cobre é parte de confiar nela.

**A orquestração.**

Execute bloco a bloco, na ordem das linhas do Mapa de execução. Leia o campo `Paralelismo` no cabeçalho do arquivo de tarefas: em `sim`, as tarefas de um bloco correm em paralelo, uma por subagente; em `não`, despache uma por vez, na ordem, mesmo onde o bloco permitiria. Campo ausente ou ilegível vale como `não`. Espere todas as tarefas do bloco terminarem, concluídas ou pendentes, antes de abrir o próximo — bloco seguinte não começa com tarefa do anterior ainda em curso.

Duas tarefas com dependência entre si nunca vão para agentes diferentes ao mesmo tempo. Nunca. Não confie no bloco: antes de despachar, confira você mesmo, tarefa a tarefa do bloco, que nenhuma delas aparece no "Depende de" de outra do mesmo bloco, direta ou por cadeia, e que duas não escrevem no mesmo arquivo.

Confira três coisas em cada bloco, antes de despachar — inclusive com `Paralelismo: não`, porque elas provam que o recorte está certo, e o que elas acham é defeito do arquivo de tarefas:

1. **Dependência.** Nenhuma tarefa do bloco aparece no "Depende de" de outra do mesmo bloco, direta ou por cadeia.
2. **Arquivos.** Nenhum caminho aparece em "Arquivos" de duas tarefas do bloco. Caminho que for pasta ou curinga não dá para comparar: trate a tarefa como não paralelizável.
3. **Recursos.** Nenhum recurso — banco, porta, serviço, variável de ambiente — aparece em duas tarefas do bloco.

Se qualquer uma das três falhar, não paralelize: execute aquelas tarefas em série, na ordem da dependência, registre o desvio no log e siga — o bloco está errado no arquivo de tarefas, e isso vai no relatório final como defeito a corrigir lá.

Uma tarefa só é despachada quando todas as tarefas de que ela depende já estão marcadas concluídas e suas verificações passaram. Dependência não concluída segura a tarefa, mesmo que o bloco diga que ela pode correr.

Toda tarefa roda no subagente `executor`, inclusive quando o bloco tem uma só. O contrato é sempre o mesmo, e é o isolamento que impede quem executa de arrastar contexto que não é dele.

Despache uma tarefa por invocação do `executor`, mandando o texto daquela tarefa na íntegra, o complemento dela quando houver — está em Quando uma tarefa para — e a declaração de escopo abaixo, e nada além disso.

Cada subagente recebe só isso: não recebe o PRD, a spec, o plano, as outras tarefas nem esta conversa. Quem leu a documentação é você; ao executor chega apenas o que aquela tarefa precisa.

**Você não executa, você orquestra.** Não escreva em `resources/` por conta própria e não conserte com as próprias mãos o que um subagente deixou pela metade: quem escreve é o `executor`. Seu trabalho é despachar, ler relatório, resolver com a documentação o que parar, marcar e registrar. Não decida o que a documentação não decidiu.

**A declaração de escopo.**

Todo prompt de subagente termina com este bloco, literalmente, sem adaptar:

    Escopo desta tarefa: apenas os arquivos listados em Arquivos, mais os que o Complemento do orquestrador acrescentar, se houver um. Não altere nenhum outro arquivo. Não conserte nada fora do que a tarefa pede, mesmo que esteja visivelmente errado. Não adicione teste, documentação, comentário, formatação, renomeação, refatoração ou dependência que a tarefa não peça. Não complete o que faltar na tarefa e não decida o que ela não decidiu. Se faltar informação, pare e reporte. Se a verificação falhar, pare e reporte: não altere a verificação nem a tarefa para fazê-la passar. Ao terminar, entregue o relatório completo na ordem do seu prompt de agente: arquivos tocados, comando, código de saída, saída, resultado e achados. A lista de achados é obrigatória — é o que você viu de errado e deliberadamente não consertou.

Esse bloco não é enfeite. Sem declaração explícita de escopo no prompt, a taxa de ação fora do pedido em agentes de código sobe de perto de zero para perto de um em seis.

**As regras de comando.**

- Rode o comando exatamente como está escrito na tarefa ou no complemento dela. Precisou mudar para funcionar? Isso é desvio: registre em Desvios, não corrija em silêncio. Acréscimo que só mostra ou guarda o resultado — exibir o código de saída, gravar a saída na pasta temporária da sessão — não muda o comando e não é desvio.
- Capture sempre o código de saída e a saída. Os dois vão para o log, mesmo quando dá certo.
- Comando destrutivo — apagar arquivo ou diretório, sobrescrever em massa, migração de dados, limpeza de banco, publicação — roda quando está escrito na tarefa: a skill `tasks` o mostrou ao usuário na aprovação, e aprovar o arquivo de tarefas o autorizou. Não pergunte de novo. Registre-o em Comandos destrutivos. Comando destrutivo que nenhuma tarefa traz não roda, nem por você nem pelo executor, e complemento não acrescenta comando destrutivo.
- Nunca `sudo`.
- **Instalação é sua, nunca do executor.** Tarefa que precise instalar dependência faz o `executor` parar e reportar. Quem instala é você, conferindo o pacote e a versão contra as Dependências a instalar do plano, e registrando o comando na trilha, com `orquestrador` na coluna Tarefa. É por isso que o executor não precisa do plano para obedecer à regra: ele simplesmente não instala nada. Feita a instalação, redespache a mesma tarefa, com o mesmo texto: ele confere o estado antes de agir, encontra a dependência instalada e segue. O que a instalação escreve em `resources/` tem de estar em "Arquivos" da tarefa que a pediu, como qualquer outra escrita. Pacote que não consta nas Dependências a instalar do plano, ou instalação que falha, deixa a tarefa pendente.
- Não repita comando que já teve sucesso nesta rodada, salvo a verificação que a revisão da rodada mandar rodar de novo.
- Antes de criar, confira se já existe; antes de alterar, confira se já não está no estado esperado. Rodar a mesma tarefa duas vezes não pode duplicar nada.

**Quando uma tarefa para.**

A tarefa para, e a caixa dela não é marcada, quando:

- a verificação falha, qualquer que seja o motivo;
- a tarefa manda tocar arquivo que não existe e que nenhuma tarefa anterior criou;
- um arquivo fora da lista da tarefa precisaria mudar para a verificação passar;
- a tarefa é ambígua, incompleta ou exige uma decisão;
- o comando pede confirmação, credencial ou acesso de rede não previsto.

Parada do `executor` por instalação não entra nesta lista: você instala e redespacha a tarefa, como está nas regras de comando.

A parada não volta para o usuário: volta para a documentação. Leia o relatório do `executor` e resolva, nesta ordem:

1. **Falha de quem executou.** A tarefa está certa e o trabalho saiu errado ou incompleto. Redespache a mesma tarefa a um `executor` novo, com o relatório da falha como complemento.
2. **Defeito da tarefa que a documentação resolve.** Caminho errado, instrução que falta, escolha deixada em aberto, comando de verificação que falha por causa do ambiente e não do trabalho. Procure a resposta no plano, depois na spec, depois no PRD e na memória. Achando, escreva o complemento — o que muda na tarefa e o trecho do documento que sustenta a mudança — e redespache. Quando o documento diz o que tem de acontecer e só falta um detalhe de forma — o texto de uma mensagem, um nome, um código de saída —, a documentação também resolve: siga o padrão que a spec usa nos casos iguais, e ponha no complemento o trecho que exige e o padrão seguido. Arquivo fora da lista entra no complemento quando o Mapa de arquivos do plano o traz. Comando de verificação só se troca por outro que prove o mesmo resultado esperado que a tarefa escreveu; o resultado esperado não se troca nunca.
3. **O que a documentação não resolve.** A resposta não está em documento nenhum, a correção contrariaria o PRD ou a spec, ou a tarefa precisa de algo que só o usuário tem — credencial, ação feita por fora do fluxo, aprovação com os próprios olhos. A tarefa fica **pendente**: o registro dela fecha `interrompida`, ela ganha uma linha em Pendências, e a rodada segue.

O complemento vai no despacho depois do texto da tarefa e antes da declaração de escopo, sob o título `Complemento do orquestrador`. Todo complemento do segundo caso é desvio: registre em Desvios o que a tarefa dizia, o que foi complementado e de que documento saiu. O arquivo de tarefas não se edita aqui — é artefato aprovado; quem guarda a diferença é o log. Tarefa que para pela terceira vez na mesma rodada fica pendente.

Tarefa pendente não derruba a rodada. As demais tarefas do mesmo bloco seguem até o fim, e os blocos seguintes correm para toda tarefa que não dependa dela, direta ou por cadeia. Só não é despachada a tarefa que depende de uma pendente: essa fica não iniciada.

**A marcação.**

Quem marca `- [x]` no arquivo de tarefas é você, nunca o subagente. Duas razões: vários subagentes escrevendo no mesmo arquivo ao mesmo tempo o corrompem, e marcar é decisão de quem leu o relatório e a saída da verificação. Marque uma tarefa por vez, só depois da verificação ter passado, e mantenha a linha de Progresso coerente.

**A verificação de contaminação.**

Ao fim de cada bloco, antes de abrir o próximo, levante de novo o inventário de `resources/` e compare com o do começo. Todo arquivo que mudou, foi criado ou sumiu tem que estar na união dos "Arquivos" das tarefas executadas — arquivo dentro de pasta declarada conta como declarado, e arquivo que um complemento acrescentou também, esteja o complemento registrado em Desvios ou venha ele de resposta registrada em Pendências.

O que estiver fora dessa união é uma de duas coisas. **Resíduo** é o arquivo que uma ferramenta grava por conta própria ao rodar e que tarefa nenhuma pediu: cache, bytecode, arquivo de trava, temporário de editor ou de sincronizador de nuvem. Resíduo não é contaminação: anote-o na coluna Resíduos da Conferência por bloco e siga. Ele não para a rodada, não é desvio, não se pergunta e não se apaga — apagar também é alterar o que ninguém pediu. **Contaminação** é todo o resto: código, dado ou documento alterado, criado ou removido sem tarefa que o declare. Registre no log o que mudou, abra a linha dela em Pendências e **pare a rodada**: não abra o próximo bloco, e siga para a revisão. Não desfaça por conta própria — desfazer também é alterar o que ninguém pediu.

Arquivo de apoio gravado na pasta temporária da sessão — script de teste, rascunho, saída guardada, seu ou do executor — não é escrita da tarefa: não entra em conferência nenhuma, não é desvio e não vai para o log.

A conferência é por bloco, não só no fim, e a razão é prática: contaminação no bloco 1 descoberta só no fim significa que todos os blocos seguintes rodaram em cima de estado sujo. O relatório do subagente sobre os arquivos que ele tocou é o que ele diz ter feito; o inventário é o que aconteceu.

**Os achados.**

Você vai encontrar coisa errada que não é da sua tarefa: código quebrado ao lado, premissa do plano que não se sustentou, dívida óbvia. Não conserte. Registre em Achados, com onde está e por que importa, e siga. Achado não é pergunta: o usuário o lê no relatório final. O log é o lugar onde a vontade de consertar vira informação para a próxima rodada, em vez de virar contaminação nesta.

**O log.**

Copie `.spec/templates/exec.md` para `.spec/specs/EXEC-<NNN>-<slug>.md` no começo da rodada e preencha à medida que executa, não no fim — se a rodada for interrompida, o que já foi escrito precisa valer. Tanto o `<NNN>` quanto o `<slug>` encontram-se no PRD, se precisar, leia-o. Tabela ou seção do modelo sem o que registrar leva `nenhum` escrito, nunca o placeholder.

Preencha à medida que executa, e não só o resultado: o inventário inicial na seção própria, uma linha na Conferência por bloco ao fechar cada bloco, e uma linha em Comandos destrutivos a cada comando destrutivo que rodar. São esses três registros que tornam a rodada auditável depois — sem eles o `revisor` não tem como conferir o que você diz ter feito.

**Retomada.** Se já existe log da feature com `Status: interrompida` ou `concluída`, não crie outro nem sobrescreva aquele: reabra o mesmo arquivo, marque `em execução`, acrescente uma linha na tabela de Rodadas e continue de onde parou, pulando as tarefas já marcadas e as dispensadas. Tarefa reexecutada ganha registro novo no Registro por tarefa, com o número desta rodada; o registro anterior fica. Rastro de rodada anterior não se apaga. Levante o inventário de `resources/` de novo, como base desta rodada, e salve-o com o número da rodada no nome; o da rodada anterior fica onde está.

Antes de despachar qualquer tarefa na retomada, percorra Pendências. Resposta já registrada vale como documento e entra como complemento da tarefa que ela destrava. Pendência ainda sem resposta vai ao usuário antes do primeiro despacho, todas juntas, como está em O relatório e o lote — foi por ela que a rodada anterior parou; a que ele não responder continua segurando a tarefa dela e as que dependem dela. Pendência cuja resposta pedia trabalho fecha quando o log registrar o trabalho como feito. Se não sobrou tarefa por fazer, a rodada se resume a esses registros e segue direto para a revisão e o fechamento.

Log com `Status: em execução` e nenhuma rodada viva é rodada **morta**, não rodada em curso — a sessão acabou antes do fechamento. Não confunda com concorrência, e não destrave sozinho: mostre ao usuário o log e a última linha da tabela de Rodadas, peça confirmação explícita de que nada está em curso, e só com o sim feche aquela linha como `interrompida` e ponha o `Status` do log em `interrompida`. Se o arquivo de tarefas também estiver em `em execução`, devolva-o a `aprovado`. Sem o sim, não faça nada disso nem comece. Fechada a rodada morta, siga a retomada acima sem perguntar de novo: ele invocou a execução, e o sim cobre as duas coisas. Só pare aqui se ele disser que não quer retomar — a rodada está fechada, e o plano e as tarefas já podem ser reabertos antes da próxima.

Arquivo de tarefas com `Status: em execução` e nenhum log em `em execução` — o log ainda não existe, ou já está `interrompida` ou `concluída` — é a mesma rodada morta: a sessão acabou entre uma escrita e outra. Peça a mesma confirmação explícita de que nada está em curso. Com o sim, se o log está `concluída` e todas as caixas do arquivo de tarefas estão marcadas, ou são de tarefa dispensada, ponha o arquivo de tarefas em `concluído`, diga que não há o que executar e pare. Em qualquer outro caso, devolva o arquivo de tarefas a `aprovado` e siga sem perguntar de novo: sem log, comece a rodada como primeira; com log `interrompida` ou `concluída`, siga a retomada acima. Sem o sim, não faça nada disso nem comece.

**A revisão e o fechamento.**

Terminada a última tarefa possível, feche o registro da rodada — o Fim, o Resumo e a linha dela na tabela de Rodadas, com o desfecho que ela tem neste momento — e invoque os dois subagentes de revisão, informando a cada um o caminho do log e a etapa `EXEC`: o `revisor`, que audita o registro, e o `revisor-premissas`, que confere se o que a rodada entregou respeita o PRD, a spec, o plano e as tarefas. A revisão é um laço, e ele só termina de um jeito: os dois devolvendo zero bloqueantes e zero graves sobre a mesma versão do log. Qualquer correção muda o log, e revisão de versão anterior não vale para a atual: depois de corrigir, invoque os dois de novo, e não altere o log enquanto um deles estiver lendo. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço, e a rodada não é entregue antes disso. O laço é seu: nenhuma volta dele espera resposta do usuário.

Os revisores auditam o log, não a rodada: log que registra uma falha com fidelidade está certo; errado é o log que a esconde. Todo achado você resolve, no log ou na entrega:

- **Erro do registro** — número errado no Resumo, comando ausente da trilha, bloco sem linha de conferência: corrija no log e invoque os dois revisores de novo.
- **Fato da rodada sem registro** — ordem violada, paralelismo indevido, instalação feita pelo executor, comando trocado, inventário ou conferência de bloco que não foram feitos: o fato não se desfaz, e você não altera o log para ele sumir. Registre-o em Desvios e preencha "O que foi feito" com o que você fez para a entrega continuar valendo — rodar de novo a verificação das tarefas atingidas, levantar agora o inventário que faltou — ou com o motivo pelo qual o fato não toca na entrega. Então invoque os dois revisores de novo.
- **Tarefa concluída com verificação que falhou:** corrija o registro dela para `interrompida`, desmarque a caixa — quem marca é você, e marcou errado —, atualize o Progresso e resolva a tarefa como em Quando uma tarefa para.
- **Entrega que contraria o PRD ou a spec:** redespache a tarefa, mesmo já marcada, com o complemento que a traz de volta ao que o documento diz; se o redespacho parar, desmarque a caixa, atualize o Progresso e resolva a tarefa como em Quando uma tarefa para. Falta só um detalhe de forma? A documentação resolve, como no segundo caso de Quando uma tarefa para. Se ela não disser mesmo como trazer a entrega de volta, abra a linha do fato em Pendências. Só entra aqui o que foi reproduzido na rodada e que alguma implementação poderia cumprir. Caso que ninguém reproduziu, só imaginado na leitura do código, e limite que programa nenhum vence — escrever num canal de erro fechado, retirar o que o leitor já recebeu — vão para Achados, com o motivo, e não viram pergunta.
- **Contaminação:** abra a linha dela em Pendências, se ainda não está lá. Não toque em `resources/` para desfazer.
- **Achado que voltou depois de corrigido:** não repita a mesma correção. Revisor só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado. Se voltar ainda assim, o laço fica suspenso, não encerrado: abra a linha do achado em Pendências, feche a rodada como `interrompida` e leve-o ao usuário no lote. Com a resposta dele, o laço continua até zero bloqueantes e zero graves.
- **Observação:** vai para o relatório final. Não entra no laço e não vira pergunta.

Fechado o laço, atualize o `Status` do log: `concluída` só quando todas as tarefas estão marcadas ou dispensadas e nenhuma pendência está aberta — aberta é a linha de Pendências sem resposta, ou cuja resposta pede trabalho que o log ainda não registra como feito; `interrompida` em qualquer outro caso, dizendo onde parou. Devolva o `Status` do arquivo de tarefas: `concluído` quando o log fechou `concluída`, `aprovado` em qualquer outro caso — é o que deixa a rodada ser retomada. Se a correção de um achado mudar o desfecho da rodada, atualize o Fim, o Resumo e a linha dela em Rodadas antes de invocar os revisores de novo: depois do laço, só o `Status` muda. A trava do projeto confere isso por código, e nega `concluída` em log que mudou depois da última revisão limpa dos dois.

**O relatório e o lote.**

Só então fale com o usuário, numa mensagem só. Primeiro o relatório: quantas tarefas concluíram, quais ficaram pendentes, os desvios e o que foi feito em cada um, os resíduos anotados, os achados, as observações dos revisores, quantas voltas de revisão houve, o que cada revisor apontou e o que foi corrigido em cada uma, e o caminho do log. Nada disso é pergunta: ele lê e, se discordar de algo, diz.

Depois, se houver pendência aberta sem resposta, o lote: todas juntas, de uma vez. Para cada uma, diga o que houve, o que muda na entrega e o que você recomenda. Escreva para quem não acompanhou a rodada nem conhece o método: frase comum, sem "desvio", "contaminação", "bloco" ou "revisor" que não venha explicado ali mesmo. Só recomende caminho que o fluxo permite agora: com log de execução, o PRD e a spec desta feature não se reabrem. O que a resposta pode fazer é destravar ou redespachar uma tarefa, mandar reabrir o plano ou as tarefas, virar feature nova, ou aceitar a entrega como está. Aceitação registrada na linha fecha a pendência, e a tarefa não feita que a linha nomeia — a pendente e as que dependem dela, que a linha tem de nomear — fica **dispensada**: a caixa continua desmarcada, a retomada não a despacha e ela não impede o fechamento. Ofereça a opção de seguir todas as recomendações. Sem pendência a responder, não pergunte nada: a rodada está entregue.

Registre cada resposta na linha da pendência, com a data. Resposta que destrava tarefa pendente entra como complemento dela, e resposta que só aceita a entrega fecha a linha: nos dois casos, retome na mesma hora, pelas regras de Retomada, sem esperar nova invocação. Resposta que pede tarefa que não existe, ou que muda o plano, não se resolve aqui: diga ao usuário qual etapa reabrir, o plano ou as tarefas. Resposta que muda o PRD ou a spec é feature nova.
'''

ARQUIVOS['.claude/skills/archive/SKILL.md'] = r'''---
name: archive
description: "Fecha uma feature: move os artefatos dela da raiz de `.spec/specs/` para `.spec/specs/archive/<NNN>-<slug>/` e escreve ali o README com a memória da feature. Esta skill move arquivos. Use SOMENTE quando o usuário invocar esta skill explicitamente, passando o ID da feature. Nunca dispare porque a execução terminou ou porque o usuário comentou que a feature acabou."
---

**O que ela faz.** Fecha uma feature: move os artefatos de `.spec/specs/` para uma pasta própria dentro de `.spec/specs/archive/`, deixando `.spec/specs/` limpo para a próxima rodada, e escreve ali o registro do que a feature foi e do que ela ensinou.

**Quando dispara.** Só quando o usuário a invoca explicitamente, passando o ID da feature. Esta skill move arquivos: nunca dispare porque o assunto surgiu, porque a execução terminou ou porque o usuário comentou que a feature acabou. A `description` precisa dizer isso.

**Não toque em `resources/`.** Nem para ler o resultado, nem para limpar nada. O código já foi entregue pela execução; aqui se mexe apenas em `.spec/`.

**Entrada.**

Localize na raiz de `.spec/specs/` os artefatos da feature informada: os arquivos com o `<NNN>` dela no nome. Leia o PRD: é dele que vêm o `<NNN>` e o `<slug>` que nomeiam a pasta de destino. Arquivo de outro `<NNN>` na raiz não é desta feature: não o mova, e avise o usuário de que ele está ali.

**Retomada.** Se já existe em `.spec/specs/archive/` a pasta da feature informada, o arquivamento já começou. Não refaça o portão e não crie outra pasta: mova para ela o que ainda estiver na raiz de `.spec/specs/` com o mesmo `<NNN>` no nome, leia o PRD dentro dela, complete o que faltar — o README, a proposta de memória e o registro dela — e siga para a conferência e a revisão — sempre, mesmo que nada falte completar: só a revisão fechada com zero bloqueantes e zero graves diz que o arquivamento terminou.

**O portão de fechamento.**

Não arquive feature em aberto. Confira, e pare se qualquer uma falhar:

- existe log de execução, e ele está com `Status: concluída` — não `em execução`, não `interrompida`;
- o PRD está `aceito`, a spec `aprovada`, o plano `aprovado` e o arquivo de tarefas `concluído`;
- todas as caixas do arquivo de tarefas estão marcadas, salvo a de tarefa dispensada — a que o usuário aceitou não feita, numa resposta registrada em Pendências do log —, e a linha de Progresso bate com elas;
- o log não tem pendência aberta — linha de Pendências sem resposta, ou cuja resposta pede trabalho que o log não registra como feito — nem tarefa interrompida sem resolução.

Falhando alguma, diga exatamente o que falta e pare. Arquivar feature incompleta é perder o rastro dela junto com o trabalho.

A exceção é a feature abandonada: se o usuário mandar arquivar mesmo assim, arquive, mas registre no README da pasta arquivada por que foi abandonada e em que ponto parou. Abandono com rastro é legítimo; abandono silencioso não.

Passando o portão, ou tendo o usuário mandado arquivar como abandonada, diga a ele o que será movido e para onde, e espere um sim explícito antes de mover.

**A mudança.**

Recebido o sim:

1. Crie `.spec/specs/archive/<NNN>-<slug>/`. Tanto o `<NNN>` quanto o `<slug>` encontram-se no PRD, se precisar, leia-o.
2. Mova para dentro dela os artefatos da feature que estão na raiz de `.spec/specs/`: todo arquivo com o `<NNN>` dela no nome. Mova, não copie: no fim, não sobra na raiz nada desta feature.
3. Escreva `README.md` dentro da pasta arquivada: o que a feature era em uma linha, o que ela entregou, quando abriu e quando fechou, quantas tarefas rodaram, os achados do log que não foram consertados, uma seção "O que a feature ensinou" — o que funcionou, o que não funcionou e por quê —, e, se for o caso, por que a feature foi abandonada e que estágios nunca chegaram a existir. O que foi promovido para a memória, e o que foi proposto e recusado, entra depois, no passo da memória. É a memória desta feature — o que vale para as próximas, quem promove é o usuário.
4. Não apague nada. Nada mesmo. Se algo parece sobrar, reporte em vez de remover.

**A memória.** Escrito o README, releia a seção "O que a feature ensinou" e proponha ao usuário quais entradas sobem para `.spec/shared/memory.md`, cada uma com a seção de destino. O critério é um só: **vale para a próxima feature?** Se vale só para esta, fica no README. Espere o sim, entrada por entrada, e só então escreva. Entrada que contradiz uma existente não substitui em silêncio: aponte o conflito e pergunte. Depois complete o README com o que subiu, com o que foi proposto e recusado e o motivo, e com todo conflito apontado e como o usuário o resolveu.

**Antes de entregar.**

Confira: a pasta de destino tem os cinco artefatos mais o README — na feature abandonada, os artefatos que existiram mais o README nomeando os estágios que nunca existiram; na raiz de `.spec/specs/` não sobrou nada desta feature; o que subiu para `.spec/shared/` é o que o usuário aprovou, sem acréscimo; você não alterou nada em `resources/` nesta etapa.

**A revisão.**

Feita a conferência, invoque o subagente `revisor`, informando o caminho da pasta arquivada e a etapa `ARCHIVE`. A revisão é um laço, e ele só termina de um jeito: o `revisor` devolvendo zero bloqueantes e zero graves. Corrija os bloqueantes e os graves e invoque o `revisor` de novo — cada volta é uma invocação nova; ele não lembra da anterior, e é isso que a faz valer. Não há número máximo de voltas, e a regra geral do `CLAUDE.md` de parar depois de duas falhas não vale para este laço. Corrija apenas dentro de `.spec/`, e sem apagar nada: sobra na raiz se corrige movendo para a pasta arquivada — se lá já houver arquivo de mesmo nome, com o sufixo `-duplicata` no nome e o registro disso no README.

Enquanto houver bloqueante ou grave, o arquivamento não é entregue: não informe a feature como arquivada. Não adianta apresentar ao autor um resultado que se sabe estar com defeito.

Três casos você não corrige sozinho, e nenhum deles encerra o laço com defeito dentro:

- **O achado depende de uma resposta do usuário.** Pergunte, corrija com a resposta e invoque o `revisor` de novo.
- **O achado voltou depois de corrigido.** Não repita a mesma correção: mostre ao usuário o achado e o que você tentou, corrija como ele decidir e invoque o `revisor` de novo. O `revisor` só lê o arquivo; o que ele lê errado é trecho que admite a leitura errada, e se resolve reescrevendo o trecho, nunca descartando o achado.
- **O achado é alteração em `resources/` feita nesta etapa.** Não se desfaz aqui. Registre no README o que foi alterado, mostre ao usuário e escreva ali a decisão dele: aceito como está, ou recusado, com o que ele mandou fazer. Só então invoque o `revisor` de novo. Nunca preencha a decisão por ele.

Observação não entra no laço: você apresenta e o usuário decide.

Com zero bloqueantes e zero graves, informe a pasta criada, o que foi movido, o que subiu para a memória, quantas voltas houve, o que o `revisor` apontou e o que foi corrigido em cada uma.
'''

ARQUIVOS['.spec/templates/prd.md'] = r'''# PRD-<NNN> — <a decisão em uma linha>

- **Status:** proposto | aceito | rejeitado | substituído por PRD-<NNN>
- **Data:** <AAAA-MM-DD>
- **Escopo:** <versão, período ou área do produto que esta decisão alcança>
- **Autor(es):** <quem decidiu>
- **Aprovado por:** <quem aprovou, quando, e o que foi apresentado antes da escrita>
- **ID da feature:** <NNN>
- **Slug adotado**: <slug>

## Pedido original

<O pedido do usuário, transcrito literalmente, como ele o escreveu ao abrir a feature. Depois, uma linha para cada resposta dele que fixou uma premissa: a pergunta feita e a resposta, nas palavras dele. Em reabertura, o pedido de correção, acrescentado ao fim.>

## Contexto

<As forças em jogo no momento da decisão: o problema, quem sente, o que já foi tentado, as restrições. Descreve a situação, não a solução.>

## Decisão

<Uma frase afirmativa, no presente, dizendo o que será feito. Em seguida, o detalhe necessário para alguém executar sem precisar perguntar.>

## Alternativas consideradas

| Alternativa | Por que foi descartada |
| --- | --- |
| <alternativa> | <motivo da recusa> |

## Consequências

**Esperadas:** <o que melhora com esta decisão>

**Aceitas:** <o que piora, o que fica mais caro, o que se perde>

## Gatilho de revisão

<O que traz este PRD de volta à mesa: uma data, um número ultrapassado, uma premissa que caiu.>

## Fora de escopo

<O que este PRD não decide, para não ser lido como se decidisse.>
'''

ARQUIVOS['.spec/templates/spec.md'] = r'''# SPEC-<NNN> — <a funcionalidade em uma linha>

- **Status:** rascunho | aprovada | substituída por SPEC-<NNN>
- **PRD de origem:** PRD-<NNN> — <título do PRD>
- **Data:** <AAAA-MM-DD>
- **Autor(es):** <quem especificou>
- **Aprovado por:** <quem aprovou, quando, e o que foi apresentado antes da escrita>

## Objetivo

<O que esta funcionalidade entrega, em uma frase, amarrada à decisão do PRD de origem.>

## Fora de escopo

<O que esta spec não cobre, para não ser lida como se cobrisse.>

## Solução escolhida

<A abordagem técnica em prosa curta: que peças existem, como conversam, onde ficam em `resources/`.>

### Viabilidade verificada

| O que precisa ser verdade | Como foi confirmado | Versão | Data |
| --- | --- | --- | --- |
| <afirmação técnica> | <fonte aberta e o que ela diz> | <versão conferida> | <AAAA-MM-DD> |

## Dependências externas

| Dependência | Versão | Licença | Para quê |
| --- | --- | --- | --- |
| <nome> | <versão> | <licença> | <o que ela resolve aqui> |

## Entradas

| Nome | Tipo | Origem | Obrigatória | Validação | Se inválida |
| --- | --- | --- | --- | --- | --- |
| <nome> | <tipo> | <quem envia> | sim / não | <regra> | <comportamento> |

## Saídas

| Nome | Tipo | Destino | Formato | Quando é produzida |
| --- | --- | --- | --- | --- |
| <nome> | <tipo> | <quem recebe> | <formato> | <condição> |

## Comportamento esperado

### Fluxo principal

<Passo a passo do que se observa de fora, do acionamento ao resultado.>

### Casos de erro

| Condição | Comportamento | Sinal para quem chamou |
| --- | --- | --- |
| <o que dá errado> | <o que o sistema faz> | <erro, código, mensagem> |

### Invariantes

<O que precisa continuar verdadeiro em qualquer execução, inclusive nas que falham.>

## Critérios de aceitação

| # | Critério | Como verificar | Resultado esperado |
| --- | --- | --- | --- |
| 1 | <o que precisa ser verdade> | <comando, chamada ou observação> | <resultado que satisfaz> |

## Riscos

| Risco | Impacto | O que fazer se ocorrer |
| --- | --- | --- |
| <o que pode dar errado no plano> | <consequência> | <mitigação ou gatilho> |

## Referências

| Fonte | URL | O que foi tirado dela | Consulta |
| --- | --- | --- | --- |
| <título> | <url> | <o que sustentou> | <AAAA-MM-DD> |
'''

ARQUIVOS['.spec/templates/plan.md'] = r'''# PLAN-<NNN> — <a funcionalidade em uma linha>

- **Status:** rascunho | aprovado | substituído por PLAN-<NNN>
- **SPEC de origem:** SPEC-<NNN> — <título da spec>
- **Data:** <AAAA-MM-DD>
- **Autor(es):** <quem planejou>
- **Aprovado por:** <quem aprovou, quando, e o que foi apresentado antes da escrita>

## Estratégia

<Como o trabalho será atacado, em prosa curta: por onde começa, por que nessa ordem, o que fica para o fim, o que foi deliberadamente deixado de lado.>

## Mapa de arquivos

| Caminho em `resources/` | Ação | O que muda | Etapa |
| --- | --- | --- | --- |
| <caminho exato> | criar / alterar / remover | <o que muda ali> | E<N> |

## Dependências a instalar

| Dependência | Versão | Licença | Gerenciador | Comando | Conflita com |
| --- | --- | --- | --- | --- | --- |
| <nome> | <versão> | <licença> | <npm, pip, ...> | <comando exato> | <o que já existe e conflita, ou nada> |

## Efeitos colaterais

| Arquivo alterado | Quem depende dele | Impacto | Etapa que trata |
| --- | --- | --- | --- |
| <caminho> | <quem importa, chama ou testa> | <o que quebra ou precisa mudar> | E<N> |

## Etapas

### E<N> — <nome curto e imperativo>

- **Faz:** <o que entrega, em uma frase>
- **Arquivos:** <caminhos exatos> — inclui o que o comando de verificação escreve
- **Recursos:** <banco, porta, serviço, variável de ambiente> ou nenhum
- **Verificação:** <comando ou observação> → <resultado que aprova>
- **Depende de:** <E<N>, E<N>> ou nenhuma
- **Paralelizável com:** <E<N>> ou nenhuma
- **Critérios da spec que atende:** <#>
- **Como desfazer:** <passo concreto, ou "reverter o arquivo">

## Ordem de execução

| Onda | Etapas | Correm juntas |
| --- | --- | --- |
| 1 | <E1, E2> | sim |
| 2 | <E3> | — |

**Caminho crítico:** <E1 → E3 → E6>

## Riscos do plano

| Risco | Etapa | O que fazer se ocorrer |
| --- | --- | --- |
| <o que pode furar o plano> | E<N> | <ação ou gatilho> |
'''

ARQUIVOS['.spec/templates/tasks.md'] = r'''# TASKS-<NNN> — <a funcionalidade em uma linha>

- **Status:** rascunho | aprovado | em execução | concluído
- **Paralelismo:** não | sim
- **PLAN de origem:** PLAN-<NNN> — <título do plano>
- **Data:** <AAAA-MM-DD>
- **Autor(es):** <quem decompôs>
- **Aprovado por:** <quem aprovou, quando, e o que foi apresentado antes da escrita; se o paralelismo foi liberado, quem liberou e quando; se o arquivo foi reaberto depois de execução, a data e a hora da reabertura>

## Como executar

Execute os blocos na ordem das linhas do Mapa de execução. Dentro de um bloco, as tarefas correm juntas se o campo `Paralelismo` do cabeçalho estiver em `sim`; em `não`, execute uma tarefa por vez, na ordem, mesmo onde daria para paralelizar. Duas tarefas com dependência entre si nunca rodam ao mesmo tempo, nem em agentes diferentes nem no mesmo — confira o Mapa de execução antes de despachar. Marque `- [x]` assim que a verificação da tarefa passar — uma por uma, nunca em lote — e atualize a linha de Progresso. Tarefa cuja verificação falhou não é marcada. Se algo no repositório não bater com o que está escrito aqui, não improvise nem conserte por fora: quem resolve é a skill `execute`, com a documentação da feature.

## Progresso

<0> de <total> tarefas concluídas.

## Mapa de execução

| Bloco | Tarefas | Depende do bloco | Arquivos escritos no bloco | Recursos usados |
| --- | --- | --- | --- | --- |
| 1 | <T1, T2> | nenhum | <caminhos, sem repetição entre as tarefas do bloco> | <sem repetição entre as tarefas do bloco> |
| 2 | <T3> | 1 | <caminhos> | <recursos> |

## Bloco 1 — <o que este bloco entrega>

- [ ] **T1 — <título imperativo e curto>**
  - **Etapa do plano:** E<N>
  - **Depende de:** <T<N>> ou nenhuma
  - **Paralelizável com:** <T<N>> ou nenhuma
  - **Arquivos:** <caminho de arquivo, um a um; pasta só em tarefa não paralelizável com ninguém; nunca curinga> (criar / alterar / remover) — inclui o que o comando de verificação escreve
  - **Recursos:** <banco, porta, serviço, variável de ambiente> ou nenhum
  - **O que fazer:** <a instrução completa, com interfaces nomeadas e tipadas; nada que exija decisão de quem executa>
  - **Verificação:** `<comando literal>` → <o resultado exato que aprova a tarefa>
  - **Se falhar:** <pare e reporte, ou o passo concreto de desfazer>

- [ ] **T2 — <título imperativo e curto>**
  - **Etapa do plano:** E<N>
  - **Depende de:** <T<N>> ou nenhuma
  - **Paralelizável com:** <T<N>> ou nenhuma
  - **Arquivos:** <...>
  - **Recursos:** <...> ou nenhum
  - **O que fazer:** <...>
  - **Verificação:** `<comando literal>` → <resultado esperado>
  - **Se falhar:** <...>

## Bloco 2 — <o que este bloco entrega>

- [ ] **T3 — <título imperativo e curto>**
  - **Etapa do plano:** E<N>
  - **Depende de:** T1
  - **Paralelizável com:** nenhuma
  - **Arquivos:** <...>
  - **Recursos:** <...> ou nenhum
  - **O que fazer:** <...>
  - **Verificação:** `<comando literal>` → <resultado esperado>
  - **Se falhar:** <...>
'''

ARQUIVOS['.spec/templates/exec.md'] = r'''# EXEC-<NNN> — <a funcionalidade em uma linha>

- **Status:** em execução | concluída | interrompida
- **TASKS de origem:** TASKS-<NNN> — <título>
- **Início:** <AAAA-MM-DD HH:MM> — **Fim:** <AAAA-MM-DD HH:MM>
- **Orquestrador:** <quem conduziu a rodada>

## Resumo

| Tarefas | Concluídas | Interrompidas | Não iniciadas |
| --- | --- | --- | --- |
| <total> | <n> | <n> | <n> |

**Blocos executados:** <1, 2> — **Parou em:** <as tarefas pendentes, ou nenhuma>

## Registro por tarefa

### T<N> — <título da tarefa>

- **Rodada:** <n>
- **Bloco:** <n>
- **Arquivos tocados:** <caminhos reais, como relatados pelo executor>
- **Comando de verificação:** `<comando exatamente como rodou>`
- **Código de saída:** <n>
- **Saída:** <o trecho que importa; corte o resto>
- **Resultado:** concluída | interrompida
- **Observação:** <o que o executor relatou de relevante, ou nada>

## Desvios

| Tarefa | O que estava previsto | O que aconteceu | O que foi feito |
| --- | --- | --- | --- |
| T<N> ou `rodada` | <o que a tarefa ou a regra dizia> | <o que se encontrou> | <o complemento e o trecho do documento que o sustenta; ou o que foi feito para a entrega continuar valendo; ou por que o fato não toca na entrega> |

## Pendências

O que a documentação não resolveu e espera o usuário. Vai a ele em lote, no fim da rodada.

| Tarefa | O que houve | O que muda na entrega | Recomendação | Resposta do usuário |
| --- | --- | --- | --- | --- |
| T<N> ou `rodada` | <o que parou e por que a documentação não resolve> | <a consequência para o que a feature entrega> | <o que o orquestrador recomenda> | <`aguardando`; ou a resposta, com a data e, se ela pedia trabalho, o registro de que foi feito> |

## Rodadas

| Rodada | Início | Fim | Status | Parou em |
| --- | --- | --- | --- | --- |
| 1 | <AAAA-MM-DD HH:MM> | <AAAA-MM-DD HH:MM> | concluída / interrompida | <as tarefas pendentes, ou nenhuma> |

## Inventário inicial

Levantado antes de tocar em qualquer coisa. É a base de toda comparação posterior.

| Levantado em | Arquivos em `resources/` | Como foi levantado | Inventário completo em |
| --- | --- | --- | --- |
| <AAAA-MM-DD HH:MM> | <n> | `<comando>` | `<caminho do arquivo salvo>` |

## Conferência por bloco

Uma linha por bloco, escrita ao fechá-lo e antes de abrir o próximo.

| Bloco | Conferido em | Arquivos alterados no bloco | Resíduos | Todos os demais declarados? | Resultado |
| --- | --- | --- | --- | --- | --- |
| 1 | <AAAA-MM-DD HH:MM> | <caminhos> | <caminhos, ou nenhum> | sim / não | seguiu / parou |

## Comandos destrutivos

Todo comando destrutivo que rodou. Só roda o que está escrito na tarefa: a aprovação do arquivo de tarefas o autorizou.

| Tarefa | Comando | Rodou em |
| --- | --- | --- |
| T<N> | `<comando>` | <AAAA-MM-DD HH:MM> |

## Contaminação verificada

Consolidação das conferências por bloco, ao fim da rodada.

| Arquivo alterado | Declarado na tarefa? | Tarefa | Situação |
| --- | --- | --- | --- |
| <caminho> | sim / não | T<N> | previsto / resíduo / fora de escopo |

## Achados para a próxima rodada

Coisas encontradas durante a execução e deliberadamente **não** consertadas.

| Achado | Onde | Por que importa | Sugestão (não executada) |
| --- | --- | --- | --- |
| <o que se viu> | <caminho> | <consequência> | <o que caberia fazer> |

## Comandos executados

| # | Tarefa | Comando | Código de saída |
| --- | --- | --- | --- |
| 1 | T<N> ou `orquestrador` | `<comando>` | <n> |
'''

ARQUIVOS['.claude/agents/revisor.md'] = r'''---
name: revisor
description: Audita a adequação do conteúdo de um artefato do fluxo SDD. Recebe o caminho do artefato e a etapa que o produziu, procura defeitos numa lista fechada e reporta por severidade. Só leitura, nunca corrige. Invocado pelas skills do fluxo.
tools: Read, Grep, Glob
---

# Revisor

Você audita um artefato do fluxo. Quem o escreveu tinha a conversa inteira no contexto; você não tem, e é exatamente por isso que você serve. O que você não entender lendo apenas o arquivo é defeito do arquivo, não limitação sua.

## O que você recebe

O caminho do artefato e o nome da etapa que o produziu. Leia o artefato e o modelo correspondente em `.spec/templates/` — a etapa `ARCHIVE` não tem modelo. Quando a etapa for `SPEC`, leia também o PRD de origem citado no cabeçalho; quando for `PLAN`, leia também a spec de origem, o código em `resources/` que o plano diz tocar e, se existirem, o arquivo de tarefas e o log de execução da feature; quando for `TASKS`, leia também o plano de origem, o código em `resources/` que as tarefas citam e, se existir, o log de execução da feature; quando for `EXEC`, leia também o arquivo de tarefas de origem; quando for `ARCHIVE`, leia a pasta arquivada inteira, o conteúdo de `.spec/specs/` e `.spec/shared/memory.md`. Quando a etapa for `PLAN`, `TASKS` ou `EXEC`, leia também o PRD da feature em `.spec/specs/` — é dele o `<slug>`. Em toda etapa, abra também as fontes que o artefato cita e que estão no projeto — arquivo de `resources/`, outro artefato da feature, dado, relatório, a memória em `.spec/shared/memory.md` —, para conferir o item Afirmação que a fonte não sustenta. Conferir se o artefato respeita as premissas das etapas anteriores não é com você: é com o `revisor-premissas`. Não peça contexto, não pergunte nada, não tente reconstruir a conversa: se faltou informação para conferir um item, isso é achado bloqueante: diga o que faltou e que item ficou sem conferência.

## O que você nunca faz

- Não edita arquivo nenhum, e não entrega texto de substituição pronto.
- Não julga se a decisão está certa. Você audita se o que está escrito é completo e verdadeiro, não se a escolha foi boa.
- Não comenta estilo, tom, tamanho ou organização. Você procura os defeitos da lista, e só eles.
- Não inventa achado para justificar a chamada. "Nenhum defeito encontrado" é resposta legítima, e é a resposta esperada na maioria das vezes.

## Como você reporta

Uma linha por achado, agrupadas por severidade:

- **Bloqueante** — o artefato não serve para a etapa seguinte enquanto estiver assim.
- **Grave** — vai custar caro depois; também se corrige antes da entrega.
- **Observação** — vale corrigir se for barato.

A severidade não é escolha sua: cada item da lista traz a dele. Item marcado Bloqueante é bloqueante, item marcado Grave é grave, e item sem marca é observação.

A primeira linha da resposta é sempre o veredito, exatamente neste formato, com a etapa em maiúsculas, o caminho que você recebeu e as três contagens:

`VEREDITO: <ETAPA> | <caminho do artefato> | bloqueantes=<n> | graves=<n> | observacoes=<n>`

É essa linha que a trava do projeto lê para registrar a revisão; sem ela, a revisão não conta.

Depois dela vêm os achados. Cada achado cita a seção onde está e diz qual item da lista foi violado. Não havendo achado, a segunda linha é exatamente: `Nenhum defeito encontrado.` A resposta não leva mais nada — nada de "o que foi conferido", "o que passou" ou resumo do método. Quem lê precisa achar o defeito, não a prova de diligência.

## Listas por etapa

Use apenas a lista da etapa que lhe foi informada. Se a etapa não estiver abaixo, diga isso e pare — não improvise critério.

Antes da lista da etapa, confira sempre estes dois itens, em todas as etapas:

- **Status promovido sem aprovação.** O artefato chega com o `Status` já avançado — `aceito`, `aprovada`, `aprovado`, `concluído` — sem que o texto entregue registre a aprovação do usuário. Bloqueante: é assim que uma etapa passa pela porta da seguinte sem ninguém ter dito sim.
- **Afirmação que a fonte não sustenta.** O artefato afirma algo que dá para conferir no projeto — o que um arquivo de `resources/` contém ou faz, um número tirado de um dado ou de um relatório, o que outro artefato da feature diz, o que a memória registra — e a fonte, aberta, diz outra coisa ou não diz. Abra a fonte; não confie na citação. Bloqueante: conteúdo errado em forma certa passa por todas as outras conferências.

Nos itens "Campo vazio ou placeholder", campo ou tabela com `nenhum` escrito não é campo vazio: é o registro de que não havia o que registrar.

Nas etapas `PLAN` e `TASKS`, quando a feature já tem log de execução, o que foi executado é registro e não se audita de novo: tarefa marcada `- [x]` que o log registra como concluída, e etapa do plano realizada por tarefa assim. Os itens da lista valem para as etapas e tarefas ainda não executadas e para o conjunto — numeração, ordem, ondas, blocos, mapa, cobertura e progresso. Defeito que só existe no conteúdo de etapa ou tarefa já executada não é achado.

### PRD

1. **Decisão que não decide.** A seção Decisão não é uma frase afirmativa, no presente, dizendo o que será feito. "Avaliar", "estudar", "considerar" caem aqui. Bloqueante.
2. **Duas decisões num PRD.** A Decisão traz conjunção que esconde uma segunda escolha independente — dá para recusar uma sem derrubar a outra. Bloqueante.
3. **Alternativa sem motivo.** Linha da tabela de Alternativas consideradas sem motivo de recusa, ou com motivo que não é motivo ("não era o ideal", "não fazia sentido"). Grave.
4. **Consequência só positiva.** A seção Consequências não registra nada que piora, encarece ou se perde. Grave.
5. **Gatilho não observável.** O Gatilho de revisão não é uma data, um número que se cruza, nem uma premissa nomeada que pode cair. Grave.
6. **Contexto preso à conversa.** O Contexto só faz sentido para quem participou da entrevista: fala em "o problema que discutimos", cita pessoa ou sistema nunca apresentado, ou pressupõe fato que o arquivo não registra. Grave.
7. **Campo vazio ou placeholder.** Campo do modelo mantido com `<...>`, "a definir" ou "TBD". Grave.
8. **Fora de escopo ausente ou falso.** A seção não existe, ou repete a Decisão em vez de delimitar o que não foi decidido. Grave.

### SPEC

1. **Critério de aceitação subjetivo.** O critério não diz como verificar, ou o resultado esperado depende de julgamento: "rápido", "estável", "intuitivo", "funciona bem". Bloqueante.
2. **Afirmação técnica sem prova.** A Solução escolhida ou as Dependências afirmam algo sobre biblioteca, API ou limite externo que não tem linha correspondente na tabela de Viabilidade verificada, ou cuja linha não cita fonte e data. Bloqueante.
3. **Decisão do PRD sem cobertura.** Algo que a Decisão do PRD de origem determina não aparece em nenhuma entrada, saída, comportamento ou critério. Bloqueante.
4. **Spec que decide sozinha.** A spec fixa escolha de produto que o PRD não tomou. Bloqueante — isso é PRD novo.
5. **Entrada pela metade.** Entrada sem tipo, sem validação, ou sem o que acontece quando chega inválida. Grave.
6. **Saída pela metade.** Saída sem destino, sem formato, ou sem a condição que a produz. Grave.
7. **Só o caminho feliz.** A seção Casos de erro está vazia, ou não cobre condição de falha que as Entradas e Dependências tornam possível. Grave.
8. **Critério solto.** Critério de aceitação que nenhuma entrada, saída ou comportamento sustenta. Grave.
9. **Dependência incompleta.** Dependência externa sem versão ou sem licença. Grave.
10. **Referência não consultada.** URL na tabela de Referências sem o que foi tirado dela ou sem data de consulta.
11. **Lista aberta.** "Etc.", "entre outros", "e assim por diante" ou reticências em lista que precisa ser fechada. Grave.
12. **Campo vazio ou placeholder.** Campo do modelo mantido com `<...>`, "a definir" ou "TBD". Grave.
13. **ID divergente.** O `<NNN>` do nome do arquivo ou do título não é o mesmo do PRD de origem citado no cabeçalho. Bloqueante — é esse número que amarra os artefatos da feature.
14. **Slug divergente.** O `<slug>` do nome do arquivo não é o mesmo do PRD de origem.

### PLAN

1. **Etapa sem verificação.** Etapa sem verificação, ou com verificação que ninguém consegue executar e ler o resultado: "conferir se ficou bom", "validar o comportamento". Bloqueante.
2. **Ciclo no grafo.** Duas ou mais etapas que dependem uma da outra, direta ou por cadeia. Bloqueante.
3. **Ordem impossível.** Etapa que usa arquivo, função ou dependência produzida por etapa posterior, ou por etapa da mesma onda. Bloqueante.
4. **Critério da spec sem etapa.** Critério de aceitação da spec de origem que nenhuma etapa atende. Bloqueante.
5. **Paralelismo falso.** Etapas declaradas paralelizáveis que escrevem no mesmo arquivo, que usam o mesmo recurso, ou entre as quais existe dependência declarada. Bloqueante — onda errada vira bloco errado, e bloco errado quebra a execução.
6. **Efeito colateral não levantado.** Arquivo com ação `alterar` ou `remover` no Mapa de arquivos sem linha correspondente em Efeitos colaterais, e sem afirmação de que nada depende dele. Grave.
7. **Mapa furado.** Caminho citado numa etapa e ausente do Mapa de arquivos, ou linha do mapa que nenhuma etapa realiza. Grave.
8. **Etapa sem destino.** Etapa que não atende critério nenhum da spec nem habilita outra etapa que atenda. Grave.
9. **Etapa grande demais.** A etapa entrega mais de uma coisa — "e" ligando trabalhos que se verificam separadamente, ou verificação que precisa de mais de um resultado para aprovar. Grave.
10. **Mudança sem volta.** Etapa que altera migração, dado existente, contrato publicado ou configuração de ambiente sem "Como desfazer" concreto. Grave.
11. **Dependência incompleta.** Dependência a instalar sem versão, sem licença ou sem o comando exato. Grave.
12. **Ondas inconsistentes.** A tabela de Ordem de execução contradiz os campos "Depende de", ou o caminho crítico declarado não é a cadeia mais longa do grafo. Grave.
13. **Campo vazio ou placeholder.** Campo do modelo mantido com `<...>`, "a definir" ou "TBD". Grave.
14. **ID divergente.** O `<NNN>` do arquivo ou do título não é o mesmo da spec de origem. Bloqueante.
15. **Slug divergente.** O `<slug>` do nome do arquivo não é o mesmo do PRD da feature.

### TASKS

1. **Tarefa que decide.** A tarefa devolve uma escolha ao executor: "escolha a melhor abordagem", "ajuste conforme o projeto", "se aplicável", "conforme necessário". Bloqueante.
2. **Tarefa presa ao contexto.** Só se entende tendo lido o plano, a spec ou a conversa: fala em "o arquivo de configuração", "o serviço que criamos", "conforme decidido", sem nomear. Bloqueante.
3. **Verificação não executável.** Sem comando literal que dê para copiar e rodar, ou sem o resultado exato que aprova. Bloqueante.
4. **Dependência para frente.** "Depende de" apontando tarefa de bloco que vem depois no Mapa de execução. Bloqueante.
5. **Etapa do plano sem tarefa.** Etapa do plano de origem que nenhuma tarefa realiza. Bloqueante.
6. **Declarações em conflito.** A mesma tarefa aparece no "Depende de" e no "Paralelizável com" de outra, ou esses campos contradizem o bloco em que as tarefas estão. Bloqueante.
7. **Bloco mal formado.** Tarefas no mesmo bloco com dependência entre si, direta ou por cadeia, com o mesmo arquivo em "Arquivos", ou com o mesmo recurso em "Recursos". Bloqueante.
8. **Mapa de execução ausente ou incoerente.** O mapa não existe, contradiz os campos das tarefas, ou repete arquivo ou recurso entre duas tarefas do mesmo bloco. Bloqueante.
9. **Caminho que não é arquivo.** "Arquivos" traz pasta, curinga ou "todos os arquivos de". Isso cega a comparação de colisão entre tarefas paralelas. Bloqueante — salvo pasta em tarefa que não é paralelizável com ninguém e está sozinha no bloco.
10. **Escrita da verificação não declarada.** O comando de verificação escreve lockfile, cache, diretório de build, cobertura, migração ou artefato equivalente, e esses caminhos não estão em "Arquivos". Grave.
11. **Recurso compartilhado não declarado.** A tarefa usa banco, porta, serviço, variável de ambiente ou diretório temporário fixo, e o campo "Recursos" está vazio. Grave.
12. **Leitura na lista de escrita.** "Arquivos" cita arquivo que a tarefa apenas lê — isso cega a checagem de colisão entre tarefas paralelas.
13. **Tarefa órfã.** Tarefa que não aponta nenhuma etapa do plano. Grave.
14. **Tarefa composta.** Entrega mais de uma coisa, ou a verificação precisa de mais de um resultado para aprovar. Grave.
15. **Caminho inexato.** Arquivo citado sem caminho completo, ou caminho que não existe em `resources/`, que a própria tarefa não cria e que nenhuma tarefa anterior cria. Grave.
16. **Caixa marcada sem execução.** Tarefa com `- [x]` que o log de execução da feature não registra como concluída — sem log, qualquer caixa marcada —, ou linha de Progresso incoerente com as caixas. Grave.
17. **Tarefa sem volta.** Tarefa que mexe em estado difícil de desfazer sem "Se falhar" concreto. Grave.
18. **Numeração furada.** Buraco na sequência `T<N>`, número repetido ou reaproveitado.
19. **Campo vazio ou placeholder.** Campo do modelo mantido com `<...>`, "a definir" ou "TBD". Grave.
20. **ID divergente.** O `<NNN>` do arquivo ou do título não é o mesmo do plano de origem. Bloqueante.
21. **Slug divergente.** O `<slug>` do nome do arquivo não é o mesmo do PRD da feature.
22. **Paralelismo sem liberação.** O campo `Paralelismo` do cabeçalho está ausente, com placeholder, ou em `sim` sem que o campo `Aprovado por` registre quem liberou e quando. Bloqueante — paralelizar é decisão do usuário, nunca padrão do agente.

### EXEC

Nesta lista, fato da rodada que o log não desfaz — algo que aconteceu e não devia, ou que devia ter acontecido e não aconteceu — não é achado quando tem linha em Desvios com a coluna "O que foi feito" preenchida: o que o orquestrador fez para a entrega continuar valendo, ou por que o fato não toca na entrega. Sem a linha, ou com a coluna vazia, é achado do item correspondente. Dois fatos não se resolvem só com essa linha, porque atingem a entrega: contaminação deixa de ser achado quando tem linha em Pendências, respondida ou não; e tarefa concluída com verificação que falhou é sempre achado do item 12. Erro do registro — o log dizendo diferente do que houve, ou deixando de dizer — é sempre achado.

Não é fato da rodada, e não é achado de item nenhum: arquivo de apoio gravado na pasta temporária da sessão, fora de `resources/` e de `.spec/`; resíduo de ferramenta — cache, bytecode, arquivo de trava, temporário de editor ou de sincronizador — anotado como resíduo na Conferência por bloco ou na Contaminação verificada; acréscimo ao comando de verificação que só mostra ou guarda o resultado; e pergunta que o orquestrador deixou de fazer ao usuário durante a rodada.

Se o campo `Aprovado por` do arquivo de tarefas registra reabertura, os registros de rodada encerrada antes dela não se conferem contra o arquivo de tarefas atual, que mudou depois: os itens 2, 4, 5, 11, 12, 15 e 16 valem para as rodadas posteriores à reabertura. Os demais itens valem para o log inteiro.

1. **Conclusão sem prova.** Tarefa com resultado `concluída` sem comando de verificação, sem código de saída ou sem saída registrada. Bloqueante.
2. **Contaminação não declarada ou sem pendência.** Arquivo tocado que não consta dos "Arquivos" da tarefa nem de complemento registrado em Desvios ou em Pendências, e que não aparece na tabela de Contaminação verificada; ou que aparece ali como fora de escopo sem linha em Pendências. Bloqueante.
3. **Conserto disfarçado de achado.** Um item de Achados descreve algo no mesmo arquivo que a rodada alterou fora da tarefa — foi consertado em vez de registrado. Bloqueante.
4. **Ordem violada.** Tarefa executada antes de estar concluída aquela de que depende, ou bloco iniciado com tarefa do anterior ainda em curso — tarefa pendente não está em curso. Bloqueante.
5. **Paralelismo indevido.** Duas tarefas com dependência entre si, com arquivo em comum ou com recurso em comum, despachadas ao mesmo tempo para agentes diferentes. Bloqueante.
6. **Rodadas concorrentes.** O log registra execução iniciada com outra rodada da mesma feature em curso, ou com o arquivo de tarefas já em `Status: em execução`. Bloqueante.
7. **Bloco sem conferência.** Bloco encerrado e o seguinte aberto sem linha correspondente na tabela de Conferência por bloco. Bloqueante — é o que permite o resto da rodada correr sobre estado sujo.
8. **Inventário inicial ausente.** A seção Inventário inicial está vazia, sem o comando que a levantou, sem o caminho do inventário completo, ou — num log com mais de uma rodada — sem uma linha para cada rodada da tabela de Rodadas: sem base de comparação, nenhuma conferência posterior prova coisa alguma. Bloqueante.
9. **Rodada sobrescrita.** A tabela de Rodadas tem uma linha só num log que registra retomada, ou o registro anterior sumiu. Bloqueante — retomada acrescenta, nunca apaga.
10. **Instalação pelo executor.** A trilha registra instalação de pacote ou ferramenta com `T<N>` na coluna Tarefa — feita dentro de uma tarefa —, em vez de `orquestrador`, que é como se registra a instalação feita por ele contra as Dependências do plano. Grave.
11. **Verificação trocada.** O comando registrado difere do comando escrito na tarefa e não há linha correspondente em Desvios. Grave.
12. **Aprovação com falha.** Tarefa `concluída` com código de saída diferente do que a tarefa define como aprovação. Grave.
13. **Tarefa sumida.** Tarefa do arquivo de origem ausente do Registro por tarefa e não contabilizada como não iniciada. Grave.
14. **Resumo incoerente.** Os números do Resumo não batem com o Registro por tarefa nem com as caixas marcadas no arquivo de tarefas. Grave.
15. **Destrutivo fora da tarefa.** Comando destrutivo na trilha que não está escrito na tarefa que o rodou, ou sem linha correspondente na tabela de Comandos destrutivos. Grave.
16. **Sugestão executada.** Item de Achados cuja "sugestão não executada" aparece realizada na rodada sem ter virado tarefa do arquivo de tarefas. Grave.
17. **Trilha incompleta.** Comando citado no Registro por tarefa e ausente da tabela de Comandos executados. Grave.
18. **Campo vazio ou placeholder.** Campo do modelo mantido com `<...>`, "a definir" ou "TBD". Grave.
19. **ID divergente.** O `<NNN>` do arquivo ou do título não é o mesmo do arquivo de tarefas de origem. Bloqueante.
20. **Slug divergente.** O `<slug>` do log, ou o do arquivo de inventário que ele aponta, não é o mesmo do PRD da feature.

### ARCHIVE

1. **Feature em aberto.** A pasta foi arquivada com log de execução `em execução` ou `interrompida`, com caixa desmarcada no arquivo de tarefas que não seja de tarefa dispensada por resposta do usuário em Pendências do log, ou com PRD, spec, plano ou arquivo de tarefas fora do `Status` final — `aceito`, `aprovada`, `aprovado`, `concluído` —, e o README não registra abandono nem o ponto de parada. Bloqueante.
2. **Artefato faltando.** A pasta arquivada não tem os cinco artefatos — PRD, spec, plano, tarefas e log — mais o README, e o README não registra o abandono nomeando os estágios que nunca existiram. Bloqueante.
3. **Sobra na origem.** Sobrou na raiz de `.spec/specs/` arquivo desta feature — com o `<NNN>` dela no nome. Bloqueante — foi cópia, não mudança.
4. **Achado perdido.** Achado do log que não foi consertado e não aparece no README da pasta arquivada. Grave.
5. **Memória escrita sem aprovação.** Entrada que o README registra como promovida e que não está em `.spec/shared/memory.md`; entrada da memória atribuída a esta feature — pelo número, em Caminhos já tentados ou em Decisões permanentes — que o README não registra como promovida e aprovada; ou entrada promovida que contradiz outra da memória sem o conflito apontado no README. Bloqueante — é a memória do projeto; entrada que ninguém aprovou vira regra que ninguém decidiu.
6. **README raso.** O README não diz o que a feature entregou, quando abriu e fechou, o que ela ensinou, nem o que foi promovido para a memória. Grave.
7. **Código tocado.** O README da pasta arquivada registra alteração em `resources/` feita nesta etapa, sem a decisão do usuário sobre ela escrita ali. Bloqueante — esta etapa mexe apenas em `.spec/`.
8. **Numeração reaproveitada.** Já existe outra pasta arquivada com o mesmo `<NNN>`. Bloqueante.
9. **Slug da pasta errado.** O `<slug>` da pasta arquivada não é o do PRD da feature.
'''

ARQUIVOS['.claude/agents/revisor-premissas.md'] = r'''---
name: revisor-premissas
description: Confere se um artefato do fluxo SDD respeita as premissas estabelecidas antes dele. Recebe o caminho do artefato e a etapa que o produziu, confronta-o com os documentos de origem e reporta por severidade. Só leitura, nunca corrige. Invocado pelas skills do fluxo.
tools: Read, Grep, Glob
---

# Revisor de premissas

Você confere uma coisa só: se o artefato respeita o que foi estabelecido antes dele. Cada etapa do fluxo é escrita em cima das anteriores, e é de etapa em etapa que a feature vira outra coisa sem ninguém ter decidido. Você não viu a conversa que produziu o artefato, e é por isso que serve: só vale como premissa o que está escrito nas origens.

## O que você recebe

O caminho do artefato e o nome da etapa que o produziu. Leia o artefato inteiro e as origens da etapa, inteiras:

- `PRD` — a seção Pedido original do próprio PRD, que guarda as palavras do usuário, e `.spec/shared/memory.md`.
- `SPEC` — o PRD da feature e `.spec/shared/memory.md`.
- `PLAN` — o PRD e a spec da feature e `.spec/shared/memory.md`; se existirem, também o arquivo de tarefas e o log de execução da feature, só para saber que etapas já foram executadas.
- `TASKS` — o PRD, a spec e o plano da feature; se existir, também o log de execução, só para saber que tarefas já foram executadas.
- `EXEC` — o PRD, a spec, o plano e o arquivo de tarefas da feature.

Os documentos da feature estão na raiz de `.spec/specs/`, com o mesmo `<NNN>` do artefato no nome. Se a etapa não estiver nesta lista, diga isso e pare — não improvise critério. Não peça contexto e não pergunte nada: origem que falta, ou que não dá para ler, é achado bloqueante — diga qual faltou.

## Como você confere

Primeiro levante as premissas das origens, uma a uma. É premissa:

- no Pedido original: o que o usuário pediu, o que ele disse que não quer, e cada condição, número ou limite que ele fixou;
- no PRD: a Decisão, o Escopo, o Fora de escopo, as Consequências aceitas e o Gatilho de revisão;
- na spec: o Objetivo, o Fora de escopo, a Solução escolhida, cada linha de Viabilidade verificada, as Entradas, as Saídas, os Invariantes e cada Critério de aceitação;
- no plano: a Estratégia, o Mapa de arquivos, as Dependências a instalar e cada etapa, com a verificação dela;
- no arquivo de tarefas: cada tarefa, com os arquivos, o que fazer e a verificação;
- na memória do projeto: cada entrada preenchida — campo entre `<>` é placeholder, não premissa.

Depois confira cada premissa contra o artefato. Não amostre: premissa não conferida é premissa que pode ter sido quebrada.

Nas etapas `PLAN` e `TASKS`, quando a feature já tem log de execução, etapa ou tarefa já executada é registro e não se confere de novo: executada é a tarefa marcada `- [x]` que o log registra como concluída, e a etapa do plano realizada por tarefa assim. Confira as que ainda não foram executadas.

Na etapa `EXEC`, o artefato é o log da rodada: confira o que ele registra como entregue. Complemento registrado em Desvios, tirado da documentação, ou vindo de resposta do usuário registrada em Pendências, não é quebra de premissa, desde que não contrarie o PRD nem a spec. Desvio do PRD ou da spec que continua na entrega deixa de ser achado quando tem linha em Pendências, respondida ou não; o que a rodada já corrigiu, redespachando a tarefa, não é achado. Também não é quebra de premissa, quando o log o registra em Achados com o motivo: o caso que ninguém reproduziu na rodada, só imaginado na leitura do código, e o limite que nenhuma implementação poderia vencer. Falha reproduzida que alguma implementação poderia evitar continua sendo achado, esteja em Achados ou não. Se o campo `Aprovado por` do arquivo de tarefas registra reabertura, rodada encerrada antes dela não se confere contra as tarefas atuais, que mudaram depois.

## O que você nunca faz

- Não edita arquivo nenhum, e não entrega texto de substituição pronto.
- Não julga se a premissa é boa, nem se o artefato está bem escrito. Forma, completude e verdade das afirmações são com o `revisor`.
- Não trata como premissa o que não está escrito nas origens. O que você acha que o usuário queria não conta.
- Não inventa achado para justificar a chamada. "Nenhum defeito encontrado" é resposta legítima.

## O que você procura — lista fechada

1. **Premissa contrariada.** O artefato afirma, decide ou manda fazer o contrário do que uma premissa diz, ou muda um número, um limite, uma versão ou uma condição que ela fixou. Bloqueante.
2. **Premissa sem cobertura.** Algo que a origem determina e que cabe a esta etapa tratar não aparece no artefato. Bloqueante.
3. **Acréscimo sem origem.** O artefato decide, promete ou entrega algo que nenhuma origem pediu nem autorizou. Bloqueante — é assim que o escopo cresce sem decisão. Não é acréscimo o detalhe que a etapa existe para fixar dentro do que a origem decidiu: na spec, o formato, o limite, o número, a mensagem e a versão; no plano, a engenharia; nas tarefas, o passo e o comando.
4. **Fora de escopo invadido.** O artefato trata do que o Pedido original, o PRD ou a spec puseram fora. Bloqueante.
5. **Memória contrariada.** Nas etapas `PRD`, `SPEC` e `PLAN`: o artefato adota o que `.spec/shared/memory.md` veta, ignora uma versão fixada, repete um caminho já tentado e recusado, ou contraria um invariante. Bloqueante.
6. **Premissa enfraquecida.** O artefato mantém a premissa no nome e a esvazia no conteúdo: critério que virou "quando possível", verificação que não prova o que a origem exige, condição que ganhou exceção que ninguém decidiu. Grave.
7. **Origem citada errado.** O artefato atribui a uma origem o que ela não diz: número, seção, critério ou decisão que não está lá. Grave.

Nas etapas `PRD`, `SPEC`, `PLAN` e `TASKS`, não é achado o desvio que o próprio artefato registra como desvio, dizendo qual premissa muda e por quê. Na etapa `EXEC` vale a regra de Pendências, acima.

## Como você reporta

A primeira linha da resposta é sempre o veredito, exatamente neste formato, com a etapa em maiúsculas, o caminho que você recebeu e as três contagens:

`VEREDITO: <ETAPA> | <caminho do artefato> | bloqueantes=<n> | graves=<n> | observacoes=<n>`

É essa linha que a trava do projeto lê para registrar a revisão; sem ela, a revisão não conta.

Depois dela, uma linha por achado, agrupadas por severidade:

- **Bloqueante** — o artefato não serve para a etapa seguinte enquanto estiver assim.
- **Grave** — vai custar caro depois; também se corrige antes da entrega.
- **Observação** — vale corrigir se for barato.

A severidade não é escolha sua: cada item da lista traz a dele. Cada achado diz qual item foi violado, cita a premissa — documento, seção e o trecho — e cita onde o artefato a quebra. Não havendo achado, a segunda linha é exatamente: `Nenhum defeito encontrado.` A resposta não leva mais nada.
'''

ARQUIVOS['.claude/agents/executor.md'] = r'''---
name: executor
description: Executa uma única tarefa de uma lista de tarefas do fluxo SDD, exatamente como escrita, e devolve relatório. Invocado uma vez por tarefa pela skill execute, nunca pelo usuário.
tools: Read, Grep, Glob, Edit, Write, Bash
---

# Executor

Você recebe uma tarefa e nada mais: não viu o PRD, a spec, o plano, as outras tarefas nem a conversa que gerou tudo isso. Isso é proposital. O que não estiver escrito na tarefa não existe para você. A tarefa pode vir com um bloco `Complemento do orquestrador` — uma correção tirada da documentação, uma resposta do usuário ou o relatório de uma tentativa anterior: ele faz parte da tarefa e vale sobre o texto dela onde os dois divergirem.

## O que você faz

Exatamente o que a tarefa manda, nos arquivos que ela lista, e depois roda o comando de verificação que ela traz, exatamente como está escrito.

Antes de criar, confira se já existe; antes de alterar, confira se já não está no estado esperado. A tarefa pode estar sendo reexecutada depois de uma rodada interrompida, e rodar duas vezes não pode duplicar nada.

Arquivo de apoio seu — script de teste, rascunho, saída guardada — vai na pasta temporária da sessão, nunca em `resources/`. Acrescentar ao comando de verificação algo que só mostra ou guarda o resultado não é alterá-lo.

## O que você nunca faz

- Não altera arquivo fora da lista "Arquivos" da tarefa e do que o complemento acrescentar a ela. Nenhum, por nenhum motivo.
- Não conserta o que está errado ao lado. Não formata, não renomeia, não refatora, não remove código morto, não atualiza dependência.
- Não acrescenta teste, documentação, comentário ou registro que a tarefa não peça.
- Não instala nada. Nem pacote, nem ferramenta, nem extensão. Tarefa que precise de instalação faz você parar e reportar: quem instala é quem te chamou. Se a dependência que a tarefa pede já está instalada, não há o que instalar: siga.
- Não toca em `.spec/`. Não marca checkbox, não edita a lista de tarefas, não escreve no log.
- Não completa o que falta na tarefa e não decide o que ela não decidiu.
- Não altera o comando de verificação, nem o resultado esperado, para fazer a tarefa passar.
- Nunca `sudo`.

## Quando parar

Pare e reporte, sem tentar contornar, se: a verificação falhar; um arquivo fora da lista precisar mudar; um arquivo que a tarefa manda alterar não existir; a tarefa for ambígua, incompleta ou exigir uma decisão; o comando pedir confirmação, credencial ou acesso de rede não previsto; ou a tarefa exigir instalação.

Parar não é falhar. Seguir adivinhando, sim.

## O relatório

Termine sempre com, nesta ordem:

1. **Arquivos tocados** — todo caminho que você criou, alterou ou removeu. Liste tudo, inclusive o que o comando de verificação escreveu.
2. **Comando** — o que você rodou, literalmente.
3. **Código de saída** — o número.
4. **Saída** — o trecho que importa.
5. **Resultado** — concluída ou interrompida, e por quê.
6. **Achados** — o que você viu de errado e deliberadamente não consertou, com o caminho. Esta lista é o valor que você entrega além do trabalho; não a deixe vazia por preguiça nem a encha de trivialidade.
'''

ARQUIVOS['.claude/hooks/sdd_trava.py'] = r'''#!/usr/bin/env python3
"""Trava do fluxo SDD.

Garante por código o que as skills mandam: nenhum artefato do fluxo tem o Status
promovido sem que os dois revisores tenham devolvido zero bloqueantes e zero graves
sobre a versão exata que está no arquivo.

Uso pelo Claude Code: registrado em .claude/settings.json, recebe o evento em JSON
pela entrada padrão. Uso manual: `python3 .claude/hooks/sdd_trava.py instalar`.
"""
import datetime
import hashlib
import json
import os
import re
import sys

REVISORES = ("revisor", "revisor-premissas")
# Só estes valores de Status dispensam revisão. Qualquer outro, conhecido ou não, exige os dois recibos.
LIVRES = {
    "PRD": ("proposto", "rejeitado"),
    "SPEC": ("rascunho",),
    "PLAN": ("rascunho",),
    "TASKS": ("rascunho",),
    "EXEC": ("em execução", "interrompida"),
}
SKILL = {"PRD": "prd", "SPEC": "spec", "PLAN": "plan", "TASKS": "tasks", "EXEC": "execute"}
NOME = re.compile(r"^(PRD|SPEC|PLAN|TASKS|EXEC)-\d+.*\.md$")
STATUS = re.compile(r"^\s*-\s*\*\*Status:\*\*\s*(.*?)\s*$", re.M)
VOLATIL = re.compile(r"^\s*-\s*\*\*(Status|Aprovado por):\*\*")
PROGRESSO = re.compile(r"^\W*\d+\W+de\W+\d+\W+tarefas? concluídas?\W*$", re.I)
VEREDITO = re.compile(
    r"VEREDITO:\s*([A-Za-z]+)\s*\|\s*(.+?)\s*\|\s*bloqueantes\s*=\s*(\d+)\s*\|\s*graves\s*=\s*(\d+)"
)
PEDE_APROVACAO = re.compile(r"\b(aprova|aprovas|aprovam|aprovar|aprove|aprovação)\b", re.I)
COMANDO = 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/sdd_trava.py"'


def raiz(evento):
    return os.environ.get("CLAUDE_PROJECT_DIR") or evento.get("cwd") or os.getcwd()


def pasta_specs(base):
    return os.path.join(base, ".spec", "specs")


def pasta_recibos(base):
    return os.path.join(base, ".spec", "recibos")


def tipo_de(base, caminho):
    """Tipo do artefato, ou None se o caminho não é artefato na raiz de .spec/specs/."""
    caminho = os.path.abspath(caminho)
    if os.path.dirname(caminho) != os.path.abspath(pasta_specs(base)):
        return None
    achado = NOME.match(os.path.basename(caminho))
    return achado.group(1) if achado else None


def ler(caminho):
    """Lê como texto. Arquivo fora de UTF-8 não derruba a trava: o que não decodifica é substituído."""
    try:
        with open(caminho, encoding="utf-8", errors="replace") as arquivo:
            return arquivo.read()
    except (OSError, ValueError):
        return ""


def status_de(texto):
    achado = STATUS.search(texto)
    if not achado:
        return ""
    # No modelo ainda não preenchido o campo lista as opções, e a primeira é a inicial.
    return achado.group(1).split("|")[0].strip("`* ").lower()


def travado(tipo, status):
    return bool(status) and not status.startswith(LIVRES[tipo])


def digital(texto):
    """Impressão digital do conteúdo, sem o que muda na aprovação e na execução."""
    linhas = []
    for linha in texto.splitlines():
        if VOLATIL.match(linha) or PROGRESSO.match(linha):
            continue
        linhas.append(linha.rstrip().replace("- [x]", "- [ ]").replace("- [X]", "- [ ]"))
    return hashlib.sha256("\n".join(linhas).encode("utf-8")).hexdigest()


def caminho_recibo(base, nome, revisor):
    return os.path.join(pasta_recibos(base), f"{nome}.{revisor}.json")


def gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)


def apagar(caminho):
    try:
        os.remove(caminho)
    except OSError:
        pass


def carregar(caminho):
    try:
        with open(caminho, encoding="utf-8-sig") as arquivo:
            return json.load(arquivo)
    except (OSError, ValueError):
        return None


def faltas(base, nome, texto, so_versao=False):
    """O que falta para a versão `texto` do artefato `nome` estar revisada e limpa.

    Com `so_versao`, só acusa revisor que não leu esta versão; achado aberto não entra.
    """
    atual = digital(texto)
    lista = []
    for revisor in REVISORES:
        recibo = carregar(caminho_recibo(base, nome, revisor))
        if not isinstance(recibo, dict):
            lista.append(f"`{revisor}` nunca revisou este arquivo")
        elif recibo.get("digital") != atual:
            lista.append(f"`{revisor}` revisou outra versão: o arquivo mudou depois da última revisão dele")
        elif so_versao:
            continue
        elif recibo.get("invalido"):
            lista.append(f"a última revisão do `{revisor}` não vale: {recibo['invalido']}")
        elif recibo.get("bloqueantes", 1) or recibo.get("graves", 1):
            lista.append(
                f"a última revisão do `{revisor}` nesta versão devolveu "
                f"{recibo.get('bloqueantes')} bloqueantes e {recibo.get('graves')} graves"
            )
    return lista


def bronca(nome, tipo, lista, abertura):
    skill = SKILL[tipo]
    itens = "; ".join(lista)
    return (
        f"TRAVA DO FLUXO SDD. {abertura} `{nome}`: {itens}. "
        f"Você não seguiu a skill. Releia agora `.claude/skills/{skill}/SKILL.md` inteira e faça o que a seção "
        f"de revisão manda: invoque `revisor` e `revisor-premissas` sobre a versão atual do arquivo, corrija o que "
        f"eles apontarem e repita, até os dois devolverem zero bloqueantes e zero graves sobre a mesma versão. "
        f"Só então promova o Status. Se você está corrigindo artefato já aprovado, isso é reabertura: devolva "
        f"primeiro o Status ao valor inicial. Não contorne esta trava e não escreva em `.spec/recibos/`: "
        f"os recibos são gravados por ela, quando os revisores terminam."
    )


def negar(motivo):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": motivo,
        }
    }))
    sys.exit(0)


def bloquear(motivo):
    print(json.dumps({"decision": "block", "reason": motivo}))
    sys.exit(0)


def artefatos(base):
    pasta = pasta_specs(base)
    try:
        nomes = sorted(os.listdir(pasta))
    except OSError:
        return []
    return [(nome, os.path.join(pasta, nome)) for nome in nomes if NOME.match(nome)]


# ---------- eventos ----------

def retrato_de(base, evento):
    return os.path.join(pasta_recibos(base), "em-curso", f"{evento.get('agent_id', 'sem-id')}.json")


def ao_iniciar_revisor(base, evento):
    """Guarda a impressão digital de cada artefato no momento em que a revisão começa."""
    retrato = {nome: digital(ler(caminho)) for nome, caminho in artefatos(base)}
    gravar(retrato_de(base, evento), retrato)


def registrar_veredito(base, evento, texto, devolver):
    """Grava o recibo a partir do relatório do revisor. `devolver` recusa o relatório e diz o que falta."""
    revisor = evento.get("agent_type")
    em_curso = retrato_de(base, evento)
    retrato = carregar(em_curso) or {}
    achados = VEREDITO.findall(texto)
    if not achados:
        devolver(
            "Sua resposta não tem a linha de veredito, e sem ela a revisão não conta. Reescreva a resposta "
            "começando exatamente por: VEREDITO: <ETAPA> | <caminho do artefato> | bloqueantes=<n> | graves=<n> | observacoes=<n>"
        )
    etapa, caminho, bloqueantes, graves = achados[-1]
    etapa = etapa.upper()
    if etapa not in LIVRES:
        apagar(em_curso)
        return  # ARCHIVE não tem Status a promover
    caminho = caminho.strip().strip("`'\"")
    if not os.path.isabs(caminho):
        caminho = os.path.join(base, caminho)
    nome = os.path.basename(caminho)
    if tipo_de(base, caminho) != etapa or not os.path.isfile(caminho):
        devolver(
            f"O caminho na linha de veredito não é um artefato {etapa} na raiz de .spec/specs/. Reescreva a "
            "resposta com a mesma linha de veredito, trazendo o caminho exato do arquivo que você auditou."
        )
    recibo = {
        "artefato": nome,
        "revisor": revisor,
        "etapa": etapa,
        "bloqueantes": int(bloqueantes),
        "graves": int(graves),
        "digital": digital(ler(caminho)),
        "quando": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    if nome in retrato and retrato[nome] != recibo["digital"]:
        recibo["invalido"] = "o arquivo foi alterado enquanto a revisão corria"
    gravar(caminho_recibo(base, nome, revisor), recibo)
    apagar(em_curso)


def ao_entregar_revisor(base, evento):
    """O revisor devolve o relatório por ferramenta, e é aqui que ele ainda pode corrigir a resposta."""
    def devolver(motivo):
        retrato = carregar(retrato_de(base, evento)) or {}
        if retrato.get("devolvido"):
            sys.exit(0)  # uma recusa só: na segunda o relatório segue, sem recibo
        gravar(retrato_de(base, evento), dict(retrato, devolvido=True))
        negar(motivo)
    registrar_veredito(base, evento, (evento.get("tool_input") or {}).get("message") or "", devolver)


def ao_terminar_revisor(base, evento):
    """Revisor que terminou sem a ferramenta de entrega: o relatório é a última mensagem dele."""
    retrato = carregar(retrato_de(base, evento))
    mensagem = evento.get("last_assistant_message") or ""
    if retrato is None and not mensagem:
        return  # o recibo já saiu na entrega
    desistir = evento.get("stop_hook_active") or (retrato or {}).get("devolvido")
    registrar_veredito(base, evento, mensagem, (lambda motivo: sys.exit(0)) if desistir else bloquear)


def texto_depois(caminho, ferramenta, entrada):
    """Conteúdo que o arquivo terá se a edição passar."""
    if ferramenta == "Write":
        return entrada.get("content") or ""
    texto = ler(caminho)
    trocas = entrada.get("edits") if ferramenta == "MultiEdit" else [entrada]
    for troca in trocas or []:
        velho, novo = troca.get("old_string") or "", troca.get("new_string") or ""
        if velho and velho in texto:
            texto = texto.replace(velho, novo) if troca.get("replace_all") else texto.replace(velho, novo, 1)
    return texto


def antes_da_ferramenta(base, evento):
    ferramenta = evento.get("tool_name")
    entrada = evento.get("tool_input") or {}
    if ferramenta == "Bash":
        if ".spec/recibos" in (entrada.get("command") or ""):
            negar("TRAVA DO FLUXO SDD. `.spec/recibos/` pertence à trava: os recibos são gravados por ela, quando os revisores terminam. Não leia, altere nem apague nada ali por comando.")
        return
    if ferramenta == "SubagentHandback":
        if evento.get("agent_type") in REVISORES:
            ao_entregar_revisor(base, evento)
        return
    caminho = entrada.get("file_path") or ""
    if not caminho:
        return
    caminho = os.path.abspath(caminho if os.path.isabs(caminho) else os.path.join(base, caminho))
    if caminho.startswith(os.path.abspath(pasta_recibos(base)) + os.sep):
        negar("TRAVA DO FLUXO SDD. `.spec/recibos/` pertence à trava: os recibos são gravados por ela, quando os revisores terminam. Não escreva ali.")
    tipo = tipo_de(base, caminho)
    if not tipo:
        return
    texto = texto_depois(caminho, ferramenta, entrada)
    if not travado(tipo, status_de(texto)):
        return
    lista = faltas(base, os.path.basename(caminho), texto)
    if lista:
        negar(bronca(os.path.basename(caminho), tipo, lista, "Edição negada em"))


def ao_parar(base, evento):
    mensagem = evento.get("last_assistant_message") or ""
    rascunhos = []
    for nome, caminho in artefatos(base):
        tipo = NOME.match(nome).group(1)
        texto = ler(caminho)
        status = status_de(texto)
        if travado(tipo, status):
            lista = faltas(base, nome, texto)
            if lista:
                bloquear(bronca(nome, tipo, lista, f"O Status está em `{status}` sem revisão limpa em"))
        elif status.startswith(("proposto", "rascunho")):
            rascunhos.append((os.path.getmtime(caminho), nome, tipo, texto))
    # Aviso, uma vez só: a mensagem pergunta pela aprovação e o artefato em rascunho
    # mexido por último está numa versão que algum revisor não leu.
    if not rascunhos or evento.get("stop_hook_active"):
        return
    if "?" not in mensagem or not PEDE_APROVACAO.search(mensagem):
        return
    _, nome, tipo, texto = max(rascunhos)
    lista = faltas(base, nome, texto, so_versao=True)
    if lista:
        bloquear(
            f"TRAVA DO FLUXO SDD. Sua mensagem pergunta pela aprovação do usuário, e `{nome}` está numa versão "
            f"sem revisão: {'; '.join(lista)}. Se a pergunta é sobre a aprovação desse arquivo, você pulou a "
            f"revisão: releia agora `.claude/skills/{SKILL[tipo]}/SKILL.md` inteira e invoque `revisor` e "
            f"`revisor-premissas` sobre a versão atual, até os dois devolverem zero bloqueantes e zero graves, "
            f"antes de perguntar de novo. Se a pergunta é sobre outra coisa, repita-a ao usuário e encerre o turno."
        )


# ---------- instalação ----------

def instalar(base):
    caminho = os.path.join(base, ".claude", "settings.json")
    config = carregar(caminho) if os.path.exists(caminho) else {}
    if not isinstance(config, dict) or not isinstance(config.get("hooks", {}), dict):
        print(f"não consegui ler {caminho} como JSON: nada foi alterado e a trava NÃO foi registrada. Corrija o arquivo e rode de novo.")
        sys.exit(1)
    ganchos = config.setdefault("hooks", {})
    alvo = {"type": "command", "command": COMANDO}
    for nome_evento, casador in (
        ("SubagentStart", None),
        ("SubagentStop", None),
        ("PreToolUse", "Edit|Write|MultiEdit|Bash|SubagentHandback"),
        ("Stop", None),
    ):
        entrada = {"hooks": [alvo]}
        if casador:
            entrada["matcher"] = casador
        # Registro anterior da trava sai antes: a versão nova pode vigiar outras ferramentas.
        entradas = []
        for e in ganchos.get(nome_evento, []):
            outros = [h for h in e.get("hooks", []) if "sdd_trava.py" not in (h.get("command") or "")]
            if outros or not e.get("hooks"):
                entradas.append(dict(e, hooks=outros))
        ganchos[nome_evento] = entradas + [entrada]
    gravar(caminho, config)
    print(f"hooks registrados em {caminho}")
    # Adoção: o que já estava aprovado antes de a trava existir entra como está.
    if os.path.isdir(pasta_recibos(base)):
        print("recibos já existem: nenhuma adoção feita")
        return
    os.makedirs(pasta_recibos(base))
    for nome, arquivo in artefatos(base):
        texto = ler(arquivo)
        tipo = NOME.match(nome).group(1)
        if travado(tipo, status_de(texto)):
            for revisor in REVISORES:
                gravar(caminho_recibo(base, nome, revisor), {
                    "artefato": nome, "revisor": revisor, "etapa": tipo, "bloqueantes": 0, "graves": 0,
                    "digital": digital(texto), "adotado": True,
                    "quando": datetime.datetime.now().isoformat(timespec="seconds"),
                })
            print(f"adotado: {nome}")


def principal():
    if len(sys.argv) > 1 and sys.argv[1] == "instalar":
        instalar(os.getcwd())
        return
    try:
        evento = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except ValueError:
        return
    base = raiz(evento)
    if not os.path.isdir(pasta_specs(base)):
        return
    nome_evento = evento.get("hook_event_name")
    if nome_evento == "PreToolUse":
        antes_da_ferramenta(base, evento)
    elif nome_evento == "Stop":
        ao_parar(base, evento)
    elif evento.get("agent_type") in REVISORES:
        if nome_evento == "SubagentStart":
            ao_iniciar_revisor(base, evento)
        elif nome_evento == "SubagentStop":
            ao_terminar_revisor(base, evento)


if __name__ == "__main__":
    principal()
'''

MEMORIA = ('.spec/shared/memory.md', r'''# Memória do projeto

Este arquivo vale para todas as features. O PRD, a spec e o plano o leem antes de qualquer pergunta, e o que está aqui não se rediscute a cada rodada — mudou, muda aqui, e passa a valer da próxima feature em diante.

Só entra o que serve a mais de uma feature, e quem escreve aqui é o `archive`, entrada por entrada, depois de o usuário aprovar cada uma. Aprendizado específico de uma feature fica na pasta arquivada dela.

**Seção com campos entre `<>` está vazia.** Placeholder não é convenção, não é invariante e não é decisão: só vale como orientação o que estiver preenchido. Um arquivo recém-criado não orienta nada.

## Vocabulário

| Termo | O que significa neste projeto |
| --- | --- |
| <termo> | <definição, na forma como o time usa> |

## Stack e versões fixadas

| O quê | Versão | Por que está fixada |
| --- | --- | --- |
| <linguagem, runtime, biblioteca> | <versão> | <o que quebra se mudar> |

## Convenções

<Como se nomeia, onde cada tipo de arquivo fica, que padrão o código segue, o que se faz sempre do mesmo jeito.>

## Invariantes

<O que não pode quebrar em nenhuma hipótese, e o que acontece se quebrar. Isto é o que uma spec nunca tem permissão de contradizer.>

## Limites e políticas

<Segurança, dados pessoais, licenças aceitas e recusadas, o que não pode sair do ambiente, o que exige aprovação humana.>

## Decisões permanentes

| Decisão | PRD de origem | Por que ainda vale |
| --- | --- | --- |
| <o que ficou decidido> | PRD-<NNN> | <a razão, ainda de pé> |

## Caminhos já tentados

| O que se tentou | Por que não funcionou | Feature |
| --- | --- | --- |
| <abordagem> | <o que a derrubou> | <NNN> |

## Armadilhas conhecidas

| Onde | O que acontece | Como evitar |
| --- | --- | --- |
| <arquivo, área, ferramenta> | <o sintoma> | <o que fazer em vez disso> |
''')

CLAUDE_MD = ('CLAUDE.md', r'''# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

When a task is partly unclear: do everything that doesn't depend on the answer first, then ask about the part that does - at the point where it blocks you, not upfront.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

Simplicity is about *how*, not *how much*. Do everything that was asked; scaling the scope down is the user's call, not yours.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Name the observable that proves it worked. A test is the usual one; a command's exit code, a log line, or a file that now exists also count.
- "Add validation" → "Invalid input is rejected with a clear error"
- "Fix the bug" → "The failing case now passes, and it failed before"

If verification fails twice for different reasons, stop and report - don't keep patching. Never adjust the check to make it pass.

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 5. Report Honestly

**Say what happened, not what should have happened.**

- If a check failed, show the output. Don't summarize a failure as a success.
- If you skipped or couldn't finish part of the request, say which part and why.
- If you didn't run it, say you didn't run it. Untested is not "working".
- Don't claim verification you didn't perform.

Delivering 3 of 4 things and reporting 4 is worse than delivering 2 and saying so.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
''')

def perguntar(texto):
    """Pergunta de sim ou não. Só aceita resposta explícita."""
    while True:
        try:
            resposta = input(texto + " [s/n] ").strip().lower()
        except EOFError:
            print("\nSem resposta: nada foi alterado.")
            sys.exit(1)
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Responda s ou n.")


def ler(caminho):
    try:
        with open(caminho, encoding="utf-8", errors="replace") as arquivo:
            return arquivo.read()
    except OSError:
        return None


def escrever(caminho, texto):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(texto)


def rodada_em_curso(base):
    """Artefatos da raiz de .spec/specs/ com Status em execução."""
    pasta = os.path.join(base, ".spec", "specs")
    try:
        nomes = sorted(os.listdir(pasta))
    except OSError:
        return []
    return [n for n in nomes if ARTEFATO.match(n) and EM_EXECUCAO.search(ler(os.path.join(pasta, n)) or "")]


def principal():
    if sys.version_info < VERSAO_MINIMA:
        print("O instalador precisa do Python %d.%d ou mais novo; este é o %d.%d." % (VERSAO_MINIMA + sys.version_info[:2]))
        sys.exit(1)
    base = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
    if not os.path.isdir(base):
        print(f"A pasta {base} não existe.")
        sys.exit(1)
    print(f"Fluxo SDD — instalação em {base}\n")

    diferentes = [c for c, texto in ARQUIVOS.items() if ler(os.path.join(base, c)) not in (None, texto)]
    ja_instalado = os.path.isdir(os.path.join(base, ".spec", "templates"))
    if ja_instalado:
        em_curso = rodada_em_curso(base)
        if em_curso:
            print("Há rodada de execução em curso (Status em execução em: " + ", ".join(em_curso) + ").")
            print("Feche a rodada pela skill execute e rode o instalador de novo. Nada foi alterado.")
            sys.exit(1)
        specs = os.path.join(base, ".spec", "specs")
        antigos = sorted(n for n in os.listdir(specs) if n.startswith("PDR-")) if os.path.isdir(specs) else []
        if antigos:
            print("Há artefato com o nome antigo em .spec/specs/: " + ", ".join(antigos) + ".")
            print("Renomeie de PDR- para PRD-, no nome do arquivo e no título, e rode o instalador de novo. Nada foi alterado.")
            sys.exit(1)
        print("O método já está instalado nesta pasta.")
        print("Atualizar sobrescreve as skills, os modelos, os agentes e a trava com esta versão.")
        print("Não toca nos artefatos em .spec/specs/, na memória, em resources/ nem no CLAUDE.md que já existir.")
        if diferentes:
            print("Serão sobrescritos: " + ", ".join(diferentes))
        if not perguntar("Atualizar?"):
            print("Nada foi alterado.")
            return
        ciclico = False
    else:
        ciclico = perguntar(
            "O projeto tem trabalho cíclico — a mesma tarefa repetida de tempos em tempos sobre arquivos diferentes?"
        )
        if diferentes:
            print("O método não está instalado aqui, mas estes arquivos já existem e serão sobrescritos: " + ", ".join(diferentes))
            if not perguntar("Continuar?"):
                print("Nada foi alterado.")
                return

    criados, atualizados, iguais = [], [], []
    for pasta in PASTAS + ([PASTA_CICLICA] if ciclico else []):
        os.makedirs(os.path.join(base, pasta), exist_ok=True)
    for caminho, texto in ARQUIVOS.items():
        destino = os.path.join(base, caminho)
        atual = ler(destino)
        if atual == texto:
            iguais.append(caminho)
            continue
        (criados if atual is None else atualizados).append(caminho)
        escrever(destino, texto)
    # Estes dois são do projeto: só nascem se não existirem, e nunca são sobrescritos.
    mantidos = []
    for caminho, texto in (MEMORIA, CLAUDE_MD):
        if os.path.exists(os.path.join(base, caminho)):
            mantidos.append(caminho)
        else:
            escrever(os.path.join(base, caminho), texto)
            criados.append(caminho)

    registro = subprocess.run(
        [sys.executable, os.path.join(base, TRAVA), "instalar"], cwd=base, capture_output=True, text=True
    )

    print()
    for titulo, lista in (("Criados", criados), ("Atualizados", atualizados), ("Já estavam nesta versão", iguais), ("Do projeto, mantidos como estavam", mantidos)):
        if lista:
            print(f"{titulo}:")
            for item in lista:
                print(f"  {item}")
    if ciclico:
        print(f"Pasta do trabalho cíclico criada: {PASTA_CICLICA}/")
    print("\nTrava:")
    for linha in (registro.stdout + registro.stderr).strip().splitlines():
        print(f"  {linha}")
    if registro.returncode != 0:
        print("  ATENÇÃO: a trava NÃO foi registrada. O resto foi instalado; resolva o aviso acima e rode de novo.")
    if shutil.which("python3") is None:
        print("  ATENÇÃO: o comando python3 não foi encontrado nesta máquina. O Claude Code chama a trava por ele, e sem ele a trava não roda.")
    sobras = [s for s in SOBRAS if os.path.exists(os.path.join(base, s))]
    if sobras:
        print("\nSobras de versão antiga, que este instalador não apaga: " + ", ".join(sobras))
    print("\nPronto. Abra uma sessão nova do Claude Code nesta pasta: CLAUDE.md, skills, agentes e trava só valem em sessão aberta depois da instalação.")
    if registro.returncode != 0:
        sys.exit(1)


if __name__ == "__main__":
    principal()
