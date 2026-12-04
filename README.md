# CMA | Centro Inteligente de Monitoramento de Ativos Rodoviários

**Enterprise Challenge 2026 | Motiva + FIAP | Sprint 1: pesquisa e documentação**

Este README é o documento central da Sprint 1. Ele reúne a pesquisa das três frentes, as opções de aprofundamento escolhidas, a proposta de dados, indicadores, regras e arquitetura do CMA e o plano para a Sprint 2.

## Equipe

**Grupo 47**

| Integrante | RM |
|---|---|
| Jean Melo | RM575012 |

## Sumário

1. [Problema e contexto](#1-problema-e-contexto)
2. [Frente 1: contexto e problema](#2-frente-1-contexto-e-problema)
3. [Frente 2: base técnica e organização dos dados](#3-frente-2-base-técnica-e-organização-dos-dados)
4. [Frente 3: arquitetura e inteligência de decisão](#4-frente-3-arquitetura-e-inteligência-de-decisão)
5. [Dados e indicadores do CMA](#5-dados-e-indicadores-do-cma)
6. [Painel operacional](#6-painel-operacional)
7. [Papel da análise computacional e da Inteligência Artificial](#7-papel-da-análise-computacional-e-da-inteligência-artificial)
8. [Plano para a Sprint 2](#8-plano-para-a-sprint-2)
9. [Decisões da equipe e limitações](#9-decisões-da-equipe-e-limitações)
10. [Como reproduzir os cálculos](#10-como-reproduzir-os-cálculos)
11. [Referências](#referências)

**Opções de aprofundamento escolhidas**

| Frente | Opção principal | Complementos |
|---|---|---|
| 1. Contexto e problema | **A**: análise de equipamentos rodoviários (cinco tipos) | |
| 2. Base técnica e dados | **C**: modelo matemático do índice de saúde (0 a 100) | A (registros simulados) e B (fluxograma de classificação) |
| 3. Arquitetura e decisão | **C**: arquitetura da solução e **A**: regras de diagnóstico e priorização | B (tendência por regressão linear) |

---

## 1. Problema e contexto

A Motiva, antigo Grupo CCR, se apresenta como a maior empresa de infraestrutura de mobilidade do Brasil, com concessões de rodovias, trilhos e aeroportos. Em sua página institucional, informa 5.044 km de rodovias administradas, por onde passam mais de dois milhões de veículos por dia [2]. A operação rodoviária é coordenada por um Centro de Controle Operacional (CCO) em Jundiaí (SP), inaugurado em fevereiro de 2025, que funciona 24 horas por dia e recebe imagens de centenas de câmeras, além de dados de tráfego, clima e incidentes [4]. A página de rodovias da empresa cita 1.254 câmeras de monitoramento [3]. Os números variam entre as páginas consultadas porque foram publicados em datas diferentes; por isso citamos cada um com a sua fonte.

Essa operação depende de equipamentos instalados ao longo da rodovia: câmeras de monitoramento (CFTV), painéis de mensagens variáveis (PMV), sistemas de análise de tráfego (SAT), estações meteorológicas (SCA) e dispositivos de comunicação de emergência (Callbox) [1]. Cada um gera registros de funcionamento, alarmes e históricos de manutenção, mas essas informações ficam espalhadas em sistemas e planilhas diferentes.

O problema, segundo o enunciado do desafio, é que o volume de alarmes não indica sozinho onde está o risco: um equipamento pode ter muitos alarmes sem risco imediato, enquanto outro, aparentemente estável, pode estar em degradação e comprometer uma operação crítica [1].

**Pergunta central:** como transformar dados de condição de ativos rodoviários em decisões de manutenção preditiva, rastreáveis e orientadas por risco, por meio de um Centro Inteligente de Monitoramento de Ativos?

**Nossa leitura do problema.** A pergunta tem três exigências, e cada uma virou um requisito da proposta:

| Exigência | O que significa para o CMA | Onde está neste documento |
|---|---|---|
| Preditiva | Não basta saber o estado de hoje; é preciso estimar para onde o equipamento está indo | Índice de saúde (3.4) e tendência por regressão (4.3) |
| Orientada por risco | A ordem de atendimento depende da condição **e** do impacto de uma falha naquele local | Criticidade e pontuação de prioridade (4.2) |
| Rastreável | Toda recomendação precisa ser explicável: quais dados, qual regra, qual resultado | Regras explícitas e registro de decisão (4.1 e 7) |

---

## 2. Frente 1: contexto e problema

### 2.1 Equipamentos e sua contribuição para a operação

| Equipamento | Função | Contribuição para segurança e continuidade |
|---|---|---|
| **CFTV** (câmeras) | Monitoramento visual da rodovia pelo CCO | Permite detectar e confirmar ocorrências, orientar equipes de atendimento e acompanhar trechos críticos |
| **PMV** (painéis de mensagens variáveis) | Exibir mensagens aos motoristas, enviadas pelo CCO | Avisa sobre acidentes, neblina, obras e desvios antes de o motorista chegar ao local |
| **SAT** (análise de tráfego) | Contar e classificar veículos, medir velocidade e densidade | Mostra como o tráfego se comporta, apoia a detecção de lentidão e o planejamento da operação |
| **SCA** (estação meteorológica) | Medir temperatura, chuva, umidade e visibilidade | Antecipa condições de risco, como neblina e chuva forte, para acionar alertas e operações especiais |
| **Callbox** (comunicação de emergência) | Ligar o usuário diretamente ao CCO | Garante um meio de pedir socorro, principalmente onde não há cobertura de celular |

Esses equipamentos funcionam em conjunto. Um exemplo: a estação meteorológica detecta queda de visibilidade, o CCO confirma pela câmera, publica o alerta no painel antes do trecho e acompanha a redução de velocidade pelo SAT. Se um deles falha, a cadeia perde um elo. Por isso a importância de um equipamento não pode ser avaliada isoladamente, e sim pelo papel que ele cumpre no trecho em que está instalado.

### 2.2 Falhas, sinais de problema e impactos

As falhas se repetem em quatro famílias, comuns a todos os tipos de equipamento:

| Família de falha | Exemplos | Informação que permite identificar |
|---|---|---|
| Alimentação | Queda de energia, bateria ou painel solar degradado | Alarmes de energia, nível de bateria, reinicializações frequentes |
| Comunicação | Perda de link com o CCO, dados chegando com atraso | Tempo sem comunicação, taxa de mensagens recebidas em relação ao esperado |
| Função principal | Câmera sem imagem, painel ilegível, sensor travado | Indicadores próprios de cada tipo (seção 2.4) |
| Desgaste e ambiente | Fim de vida útil, poeira, umidade, vandalismo | Idade, histórico de falhas repetidas, inspeções em campo |

O impacto de uma indisponibilidade depende de **onde** e **quando** ela acontece. Uma câmera fora do ar em um túnel deixa o CCO sem visão de um local onde um veículo parado é grave; a mesma falha em um trecho coberto por outra câmera tem efeito menor. Essa diferença é a base do conceito de criticidade operacional usado na Frente 3.

Há também um impacto contratual. Em concessões federais, a disponibilidade desses sistemas é parâmetro de desempenho fiscalizado pela agência reguladora. O Programa de Exploração da Rodovia (PER) da BR-381, por exemplo, fixa para cada sistema um tempo máximo de indisponibilidade contínua por equipamento e um percentual mínimo de funcionamento mensal do conjunto [5]:

| Sistema (nomenclatura do PER) | Indisponibilidade máxima por equipamento | Performance mínima do sistema no mês |
|---|---|---|
| CFTV | 24 h em trecho crítico, 72 h nos demais | 99% |
| PMV fixo | 48 h em trecho crítico, 72 h nos demais | 97% |
| PMV móvel | 6 h | não definido |
| SAT | 72 h | 97% |
| SMM (monitoramento meteorológico) | 72 h | 97% |
| Sistema de comunicação (sem fio) | 24 h | 98% |

Fonte: Tabela 1 do item 3.4.12 do PER da BR-381/MG/SP [5]. Usamos esse documento como referência regulatória pública; cada contrato de concessão pode ter valores diferentes.

O mesmo documento determina que a concessionária mantenha um painel atualizado automaticamente pela telemetria dos equipamentos para demonstrar a performance dos sistemas e os tempos de indisponibilidade, e que a vida útil dos equipamentos seja acompanhada por um sistema de gerência específico [5]. Ou seja, monitorar a condição dos ativos já é uma obrigação; a proposta do CMA é usar esses mesmos dados para decidir antes da falha.

### 2.3 Manutenção corretiva, preventiva e preditiva

A norma brasileira ABNT NBR 5462 é a referência usual para a terminologia dos tipos de manutenção [6][7]. Resumimos as três abordagens:

| | Corretiva | Preventiva | Preditiva |
|---|---|---|---|
| Quando acontece | Depois da falha | Em intervalos fixos de tempo ou de uso | Quando os dados de condição indicam necessidade |
| Base da decisão | O equipamento parou | Calendário ou plano do fabricante | Monitoramento e análise de indicadores |
| Vantagem | Simples; não exige planejamento | Previsível; reduz falhas inesperadas | Intervém no momento certo; reduz desperdício e paradas |
| Desvantagem | Parada não planejada, risco operacional e custo maior | Pode trocar ou revisar o que ainda estava bom | Exige monitoramento contínuo e tecnologia |
| Exemplo em rodovia | Trocar a fonte de um PMV que apagou | Limpar as lentes das câmeras a cada seis meses | Programar a troca de uma estação cujo índice de saúde cai semana após semana |

Fonte: elaboração da equipe com base em [6].

**Por que acompanhar continuamente.** As três abordagens continuam existindo; o que muda é a proporção. Com acompanhamento contínuo: (1) parte das corretivas vira intervenção programada, feita em horário de menor tráfego e com a peça em mãos; (2) a preventiva deixa de ser igual para todos e passa a ser mais frequente onde os dados mostram desgaste; (3) o tempo de indisponibilidade cai, o que protege o usuário e o cumprimento dos parâmetros de desempenho; (4) cada decisão fica registrada com os dados que a justificaram.

### 2.4 Aprofundamento (Opção A): análise de cinco equipamentos

Analisamos os cinco tipos citados no desafio. Para cada um, descrevemos função, problemas, dados que poderiam ser monitorados e consequências de uma falha.

**CFTV (câmeras de monitoramento)**

| Aspecto | Análise |
|---|---|
| Função | Monitoramento visual da rodovia, vias marginais e edificações. O PER da BR-381 exige cobertura dos trechos críticos (travessias urbanas, serras e túneis) e de pelo menos 30% dos demais trechos [5] |
| Problemas possíveis | Perda do sinal de vídeo; imagem degradada por lente suja, foco ou falha da iluminação noturna; câmera móvel travada em uma posição; falha de energia ou de comunicação |
| Dados monitoráveis | Estado (online ou offline), tempo sem sinal, alarmes de comunicação e de energia, indicador de qualidade da imagem, temperatura do gabinete |
| Consequência da falha | Ponto cego para o CCO. Ocorrências demoram mais para ser detectadas e confirmadas, o que atrasa o atendimento |

**PMV (painéis de mensagens variáveis)**

| Aspecto | Análise |
|---|---|
| Função | Informar o motorista em tempo real, com mensagens programadas ou enviadas pelo CCO. O PER recomenda instalação cerca de 2 km antes de acessos estratégicos, para permitir a decisão de sair da rodovia, e exige legibilidade a 300 m a 80 km/h [5] |
| Problemas possíveis | Módulos de LED apagados, que tornam a mensagem ilegível; perda de comunicação, que deixa uma mensagem antiga na tela; falha de energia; brilho inadequado por defeito no ajuste de luminosidade |
| Dados monitoráveis | Estado da comunicação, percentual de módulos com defeito, confirmação da última mensagem enviada, alarmes de energia |
| Consequência da falha | O motorista não recebe o alerta. Uma mensagem desatualizada é pior que um painel apagado, porque reduz a confiança nas próximas mensagens |

**SAT (sistema de análise de tráfego)**

| Aspecto | Análise |
|---|---|
| Função | Fornecer contagem, velocidade, classificação e comprimento dos veículos, intervalo entre veículos e densidade do tráfego, cobrindo todas as faixas 24 horas por dia [5] |
| Problemas possíveis | Perda de contagem em uma faixa; leituras incoerentes, como velocidade zero com fluxo alto; descalibração; falha de comunicação |
| Dados monitoráveis | Registros recebidos em relação ao esperado, faixas ativas, testes de coerência das leituras, alarmes |
| Consequência da falha | O CCO fica sem dados de fluxo naquele ponto. O efeito sobre a segurança é menos imediato, mas a detecção de lentidão e o planejamento ficam prejudicados |

**SCA (estação meteorológica)**

| Aspecto | Análise |
|---|---|
| Função | Medir temperatura, precipitação, umidade e visibilidade. No PER, o sistema equivalente é chamado de SMM, e o monitoramento, inclusive de neblina, é coordenado pelo CCO [5] |
| Problemas possíveis | Sensor travado em um valor constante; leituras fora da faixa fisicamente possível; perda de comunicação; falha de alimentação |
| Dados monitoráveis | Frequência de envio das leituras, variação dos valores ao longo do tempo, nível de bateria, comparação com a estação mais próxima |
| Consequência da falha | Neblina ou chuva forte deixam de ser detectadas a tempo, e os alertas aos motoristas atrasam. É uma falha silenciosa: o equipamento continua "ligado", mas a informação não é confiável |

**Callbox (comunicação de emergência)**

| Aspecto | Análise |
|---|---|
| Função | Permitir que o usuário fale com o CCO em uma emergência, sem depender do celular |
| Problemas possíveis | Sem linha ou sem áudio; botão danificado; bateria ou painel solar degradado; vandalismo |
| Dados monitoráveis | Resultado de testes periódicos de chamada, nível de bateria, estado da comunicação, registro de chamadas |
| Consequência da falha | O usuário fica sem meio de pedir socorro. O problema só aparece quando alguém precisa do equipamento, por isso o teste periódico é o dado mais importante |

Observação: o PER da BR-381 que consultamos não lista o Callbox na tabela de disponibilidade e prevê a chamada de emergência por aplicativo, com botão de alerta e geolocalização integrados ao CCO [5]. Como o desafio da Motiva inclui o Callbox, adotamos para ele, como hipótese, o limite de 24 h do sistema de comunicação.

### 2.5 Conclusões da Frente 1

1. **Os cinco equipamentos falham de formas parecidas** (energia, comunicação, função principal, desgaste). Isso permite um modelo de dados único para todos, com poucos campos específicos por tipo.
2. **Disponibilidade é o indicador mais importante**, porque é o que afeta o usuário e o que o regulador mede. Ela recebe o maior peso no índice de saúde.
3. **Existem falhas silenciosas**: a estação com sensor travado e o Callbox sem linha parecem normais até serem necessários. O CMA precisa de testes de coerência e de testes periódicos, não só de alarmes.
4. **O mesmo defeito tem pesos diferentes conforme o local.** Por isso separamos condição (índice de saúde) de criticidade (impacto no trecho).

---

## 3. Frente 2: base técnica e organização dos dados

### 3.1 Cadastro e histórico dos equipamentos

O CMA mantém dois conjuntos de informação por ativo.

**Cadastro** (muda pouco; um registro por equipamento)

| Atributo | Descrição | Exemplo |
|---|---|---|
| `id` | Identificador único | `PMV-007` |
| `tipo` | CFTV, PMV, SAT, SCA ou CALLBOX | `PMV` |
| `rodovia`, `km`, `sentido` | Localização na via | km 58, sentido norte |
| `latitude`, `longitude` | Coordenadas para o mapa do painel | |
| `segmento` | Característica do trecho | acesso à serra |
| `trecho_critico` | Se está ou atua em trecho operacional crítico | S |
| `criticidade` | Impacto operacional de uma falha, de 1 a 5 (seção 4.2) | 5 |
| `instalacao`, `vida_util_anos` | Data de instalação e vida útil esperada | 2017-02, 10 anos |
| `intervalo_preventiva` | Dias previstos entre manutenções preventivas | 180 |
| `estado` | OPERANTE, DEGRADADO ou INOPERANTE | DEGRADADO |

**Histórico** (cresce continuamente; uma lista de eventos por equipamento)

| Atributo | Descrição |
|---|---|
| `id_ativo` | A qual equipamento o evento pertence |
| `data_hora` | Quando ocorreu |
| `tipo_evento` | ALARME, FALHA, INSPEÇÃO ou MANUTENÇÃO |
| `severidade` | BAIXA, MÉDIA ou ALTA (para alarmes) |
| `descricao` | Texto do alarme ou do serviço executado |
| `horas_indisponivel` | Tempo fora de operação associado ao evento |
| `ordem_servico` | Referência da intervenção, quando houver |

Do histórico saem os indicadores usados no índice de saúde: disponibilidade nos últimos 30 dias, alarmes por severidade, falhas nos últimos 90 dias e dias desde a última preventiva.

### 3.2 Estruturas de dados, busca e ordenação

| Necessidade | Estrutura ou algoritmo | Justificativa |
|---|---|---|
| Localizar um ativo pelo ID | Dicionário (chave-valor) com o ID como chave | Acesso direto, sem percorrer todos os registros |
| Guardar os eventos de um ativo | Lista, em ordem cronológica | Novos eventos entram no fim; a ordem do tempo é preservada |
| Listar ativos por tipo ou segmento | Busca sequencial com condição | O filtro pode usar qualquer atributo; para o volume de uma rodovia, o custo é baixo |
| Localizar ativos próximos a um km | Lista ordenada por km e busca binária | Com a lista ordenada, a busca divide o intervalo pela metade a cada passo |
| Montar a fila de manutenção | Ordenação pela pontuação de prioridade, da maior para a menor | A fila é o principal produto do sistema |
| Atender a fila | Fila de prioridade: sai primeiro quem tem maior pontuação | Diferente de uma fila comum, a ordem não é a de chegada |

Essas estruturas e algoritmos são os estudados no curso [8]. No experimento desta Sprint, o cadastro é um dicionário e a fila é ordenada por inserção, algoritmo simples e adequado a listas pequenas e quase ordenadas, como uma fila que muda pouco de um dia para o outro.

Exemplo de registro e de operações de consulta e atualização:

```python
ativos = {
    "PMV-007": {"tipo": "PMV", "km": 58, "criticidade": 5, "estado": "DEGRADADO",
                "disp_30d": 93.5, "falhas_90d": 3},
}
historico = {"PMV-007": []}

# consulta direta pelo ID
ativo = ativos["PMV-007"]

# consulta por condição (busca sequencial)
criticos_na_serra = [a for a in ativos.values() if a["criticidade"] == 5]

# atualização: um novo evento entra no histórico e altera o cadastro
historico["PMV-007"].append({"data_hora": "2026-12-01 14:20", "tipo_evento": "FALHA",
                             "descricao": "perda de comunicação", "horas_indisponivel": 6})
ativos["PMV-007"]["falhas_90d"] += 1
```

### 3.3 Algoritmos, condicionais, repetições e funções

- **Repetições** percorrem o histórico de cada ativo para contar alarmes por severidade, somar horas de indisponibilidade e calcular a disponibilidade do período.
- **Funções** isolam cada cálculo (`componentes`, `indice_saude`, `classificar`, `prioridade`, `recomendar`). Cada regra fica em um só lugar, pode ser testada separadamente e alterada sem afetar as demais.
- **Estruturas condicionais** transformam números em decisões: `if / elif / else` para a classe de condição e para a ação recomendada.

A sequência completa está no fluxograma da seção 3.5 e no arquivo [`experimentos/cma_prototipo.py`](experimentos/cma_prototipo.py).

### 3.4 Aprofundamento (Opção C): modelo do índice de saúde

O índice de saúde (IS) resume a condição de um equipamento em um número de 0 (pior) a 100 (melhor). Ele é uma soma ponderada de cinco componentes, cada um normalizado entre 0 e 1.

**Variáveis de entrada**

| Variável | Origem | Unidade |
|---|---|---|
| Disponibilidade nos últimos 30 dias | Histórico (horas em operação / horas previstas) | % |
| Alarmes nos últimos 30 dias, por severidade | Histórico | quantidade |
| Falhas com intervenção corretiva nos últimos 90 dias | Histórico | quantidade |
| Dias desde a última preventiva e intervalo previsto | Histórico e cadastro | dias |
| Idade e vida útil esperada | Cadastro | anos |

**Componentes** (a função `limitar` mantém o resultado entre 0 e 1)

```
D = limitar((disponibilidade − 90) / 10)                    disponibilidade
A = 1 − limitar(alarmes_ponderados / 20)                    alarmes
    alarmes_ponderados = 1 × baixos + 2 × médios + 4 × altos
F = 1 − limitar(falhas_90d / 4)                             falhas
M = 1 − limitar(dias_desde_preventiva / intervalo − 1)      manutenção em dia
V = 1 − limitar(idade / vida_útil)                          vida útil restante
```

**Fórmula**

```
IS = 100 × (0,35 × D + 0,20 × A + 0,20 × F + 0,15 × M + 0,10 × V)
```

**Classes de condição**

| Índice de saúde | Classe |
|---|---|
| 80 a 100 | NORMAL |
| 50 a 79 | ATENÇÃO |
| 0 a 49 | CRÍTICO |
| qualquer valor, com estado INOPERANTE | CRÍTICO |

**Justificativa dos pesos e dos limites**

| Componente | Peso | Por quê |
|---|---|---|
| D, disponibilidade | 35% | É o efeito direto sobre a operação e o que o regulador mede. Os mínimos contratuais ficam entre 97% e 99% [5]; por isso, 90% já é tratado como zero: um equipamento nesse nível está muito abaixo do aceitável |
| A, alarmes | 20% | Alarmes são sintomas antecipados. A ponderação por severidade evita que muitos alarmes leves pesem mais que poucos alarmes graves, que é o problema descrito no desafio |
| F, falhas | 20% | Falhas repetidas em 90 dias indicam causa não resolvida |
| M, manutenção em dia | 15% | Preventiva atrasada aumenta o risco mesmo sem sintomas. O componente só começa a cair depois que o intervalo previsto é ultrapassado e chega a zero com o dobro do intervalo |
| V, vida útil | 10% | Equipamento perto do fim da vida útil tende a falhar mais, mas a idade sozinha não deve condenar um ativo que funciona bem |

Os pesos são hipóteses iniciais da equipe. Eles serão calibrados quando houver histórico real de falhas (seção 9).

**Aplicação em três equipamentos simulados**

**CFTV-014** (câmera em travessia urbana, 5,75 anos de uso)

| Componente | Cálculo | Valor | Peso | Contribuição |
|---|---|---|---|---|
| D | (99,6 − 90) / 10 | 0,96 | 0,35 | 33,6 |
| A | 1 − (1 × 1 + 0 × 2 + 0 × 4) / 20 = 1 − 1 / 20 | 0,95 | 0,20 | 19,0 |
| F | 1 − 0 / 4 | 1,00 | 0,20 | 20,0 |
| M | 40 / 180 = 0,22 (dentro do intervalo) | 1,00 | 0,15 | 15,0 |
| V | 1 − 5,75 / 8 | 0,28 | 0,10 | 2,8 |
| **IS** | soma das contribuições | | | **90,4** |

Classe: **NORMAL**.

**PMV-003** (painel em travessia urbana, com uma falha recente)

| Componente | Cálculo | Valor | Peso | Contribuição |
|---|---|---|---|---|
| D | (98,7 − 90) / 10 | 0,87 | 0,35 | 30,5 |
| A | 1 − (3 × 1 + 1 × 2 + 0 × 4) / 20 = 1 − 5 / 20 | 0,75 | 0,20 | 15,0 |
| F | 1 − 1 / 4 | 0,75 | 0,20 | 15,0 |
| M | 150 / 180 = 0,83 (dentro do intervalo) | 1,00 | 0,15 | 15,0 |
| V | 1 − 7,25 / 10 | 0,28 | 0,10 | 2,8 |
| **IS** | soma das contribuições | | | **78,2** |

Classe: **ATENÇÃO**.

**PMV-007** (painel que antecede a serra, com preventiva atrasada)

| Componente | Cálculo | Valor | Peso | Contribuição |
|---|---|---|---|---|
| D | (93,5 − 90) / 10 | 0,35 | 0,35 | 12,2 |
| A | 1 − (8 × 1 + 5 × 2 + 2 × 4) / 20 = 1 − 26 / 20 | 0,00 | 0,20 | 0,0 |
| F | 1 − 3 / 4 | 0,25 | 0,20 | 5,0 |
| M | 260 / 180 = 1,44; 1 − (1,44 − 1) | 0,56 | 0,15 | 8,3 |
| V | 1 − 9,83 / 10 | 0,02 | 0,10 | 0,2 |
| **IS** | soma das contribuições | | | **25,7** |

Classe: **CRÍTICO**.


**Resultado para os 12 equipamentos simulados**

| Ativo | Tipo | Disp. 30 d (%) | Alarmes pond. | Falhas 90 d | D | A | F | M | V | IS | Classe |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CFTV-014 | CFTV | 99,6 | 1 | 0 | 0,96 | 0,95 | 1,00 | 1,00 | 0,28 | **90,4** | NORMAL |
| CFTV-031 | CFTV | 96,2 | 18 | 2 | 0,62 | 0,10 | 0,50 | 0,89 | 0,00 | **47,0** | CRÍTICO |
| CFTV-047 | CFTV | 99,9 | 0 | 0 | 0,99 | 1,00 | 1,00 | 1,00 | 0,51 | **94,8** | NORMAL |
| PMV-003 | PMV | 98,7 | 5 | 1 | 0,87 | 0,75 | 0,75 | 1,00 | 0,28 | **78,2** | ATENÇÃO |
| PMV-007 | PMV | 93,5 | 26 | 3 | 0,35 | 0,00 | 0,25 | 0,56 | 0,02 | **25,7** | CRÍTICO |
| PMV-011 | PMV | 99,4 | 1 | 0 | 0,94 | 0,95 | 1,00 | 1,00 | 0,54 | **92,3** | NORMAL |
| SAT-005 | SAT | 99,1 | 2 | 0 | 0,91 | 0,90 | 1,00 | 1,00 | 0,37 | **88,5** | NORMAL |
| SAT-009 | SAT | 91,0 | 26 | 2 | 0,10 | 0,00 | 0,50 | 0,90 | 0,00 | **27,1** | CRÍTICO |
| SCA-002 | SCA | 99,0 | 6 | 0 | 0,90 | 0,70 | 1,00 | 1,00 | 0,33 | **83,8** | NORMAL |
| SCA-004 | SCA | 99,7 | 0 | 0 | 0,97 | 1,00 | 1,00 | 1,00 | 0,48 | **93,8** | NORMAL |
| CBX-021 | Callbox | 62,0 | 22 | 4 | 0,00 | 0,00 | 0,00 | 0,33 | 0,05 | **5,5** | CRÍTICO |
| CBX-033 | Callbox | 98,2 | 4 | 1 | 0,82 | 0,80 | 0,75 | 1,00 | 0,42 | **78,9** | ATENÇÃO |

Os dados de entrada estão em [`dados/ativos_simulados.csv`](dados/ativos_simulados.csv).

### 3.5 Complementos: registros simulados (Opção A) e fluxograma (Opção B)

**Registros simulados.** Criamos 12 equipamentos em um trecho fictício de 120 km, com dois segmentos críticos: uma travessia urbana (km 0 a 20) e uma serra com neblina e túnel (km 58 a 85). O conjunto cobre os cinco tipos de equipamento e as três condições (normal, atenção e crítica).

| ID | Tipo | km | Segmento | Trecho crítico | Criticidade | Instalação | Vida útil (anos) | Estado | Dias desde a preventiva / intervalo |
|---|---|---|---|---|---|---|---|---|---|
| CFTV-014 | CFTV | 8 | travessia urbana | sim | 4 | 2021-03 | 8 | OPERANTE | 40 / 180 |
| CFTV-031 | CFTV | 72 | túnel na serra | sim | 5 | 2018-06 | 8 | DEGRADADO | 200 / 180 |
| CFTV-047 | CFTV | 101 | planalto | não | 2 | 2023-01 | 8 | OPERANTE | 30 / 180 |
| PMV-003 | PMV | 18 | travessia urbana | sim | 4 | 2019-09 | 10 | OPERANTE | 150 / 180 |
| PMV-007 | PMV | 58 | acesso à serra | sim | 5 | 2017-02 | 10 | DEGRADADO | 260 / 180 |
| PMV-011 | PMV | 110 | planalto | não | 3 | 2022-05 | 10 | OPERANTE | 60 / 180 |
| SAT-005 | SAT | 25 | planalto | não | 2 | 2020-08 | 10 | OPERANTE | 90 / 365 |
| SAT-009 | SAT | 88 | planalto | não | 2 | 2016-11 | 10 | DEGRADADO | 400 / 365 |
| SCA-002 | SCA | 66 | serra com neblina | sim | 5 | 2020-04 | 10 | OPERANTE | 170 / 180 |
| SCA-004 | SCA | 40 | planalto | não | 3 | 2021-10 | 10 | OPERANTE | 50 / 180 |
| CBX-021 | Callbox | 75 | serra sem cobertura celular | sim | 5 | 2015-07 | 12 | INOPERANTE | 300 / 180 |
| CBX-033 | Callbox | 95 | planalto | não | 3 | 2019-12 | 12 | OPERANTE | 120 / 180 |

**Fluxograma de classificação.** O processamento de um equipamento segue sempre a mesma sequência:

![Fluxograma de classificação de um equipamento](assets/fluxograma_classificacao.png)

### 3.6 Conclusões da Frente 2

1. **Um número só não basta.** O índice resume a condição, mas o CMA guarda os cinco componentes, porque é neles que o técnico vê o motivo: disponibilidade baixa pede uma ação, preventiva atrasada pede outra.
2. **A regra de exceção é necessária.** Um equipamento inoperante há poucas horas ainda teria índice razoável pela média de 30 dias. Por isso o estado INOPERANTE força a classe crítica.
3. **O modelo responde ao problema do desafio.** O SAT-009 tem o maior número de alarmes do conjunto e índice 27,1; a SCA-002 tem poucos alarmes e índice 83,8. Só o índice não mostraria qual atender primeiro. Isso é resolvido na Frente 3, com criticidade e tendência.

---

## 4. Frente 3: arquitetura e inteligência de decisão

### 4.1 Arquitetura do CMA (Opção C)

O CMA é organizado em cinco camadas. Cada camada recebe dados da anterior e entrega um resultado mais elaborado para a seguinte.

![Arquitetura do Centro Inteligente de Monitoramento de Ativos](assets/arquitetura.png)

| Camada | Responsabilidade | Entrada | Saída |
|---|---|---|---|
| 1. Aquisição | Receber os dados das fontes, por telemetria ou por importação de planilhas | Estado e alarmes dos equipamentos, registros de manutenção, cadastro | Dados brutos |
| 2. Organização | Validar, padronizar e armazenar | Dados brutos | Cadastro único por ID e histórico de eventos por ativo |
| 3. Análise e indicadores | Calcular os indicadores, o índice de saúde e a tendência | Cadastro e histórico | Índice de saúde, componentes e inclinação da tendência |
| 4. Diagnóstico e decisão | Classificar, pontuar a prioridade, recomendar a ação e registrar a decisão | Índice, tendência e criticidade | Classe, prioridade, ação e registro rastreável |
| 5. Apresentação | Mostrar o resultado a quem decide | Resultados da camada 4 | Painel, fila de manutenção, relatórios e alertas |

**Fluxo de informação.** Os dados entram pela camada 1 a cada ciclo de atualização. A camada 2 descarta registros inválidos (por exemplo, disponibilidade acima de 100%) e associa cada evento ao ativo correto. A camada 3 recalcula os indicadores apenas dos ativos que receberam eventos novos. A camada 4 aplica as regras da seção 4.2 e grava, para cada recomendação, os dados usados, a regra acionada e o resultado. A camada 5 exibe a fila atualizada. Quando a manutenção é executada, a ordem de serviço volta como novo evento do histórico, e o índice do ativo é recalculado: esse retorno fecha o ciclo e permite verificar se a intervenção resolveu o problema.

**Por que separar análise (camada 3) de decisão (camada 4).** O índice de saúde descreve o equipamento; a prioridade depende também do contexto operacional. Mantendo as duas coisas separadas, a Motiva pode alterar a criticidade de um trecho, por exemplo durante uma obra ou uma operação de feriado, sem mexer no cálculo da condição.

### 4.2 Regras de diagnóstico e priorização (Opção A)

**Passo 1: criticidade operacional.** Cada ativo recebe uma nota de 1 a 5 que representa o impacto de sua falha naquele local.

| Criticidade | Critério | Exemplo |
|---|---|---|
| 5 | Falha deixa um trecho crítico sem o único meio de detectar ou avisar um risco | Câmera de túnel; estação em serra com neblina; Callbox onde não há sinal de celular; PMV que antecede a serra |
| 4 | Equipamento em trecho crítico, com alternativa parcial | Câmera ou PMV em travessia urbana com outros equipamentos próximos |
| 3 | Trecho comum com alto volume, ou equipamento sem redundância próxima | PMV ou estação em planalto |
| 2 | Trecho comum com redundância, ou função de apoio | SAT em planalto; câmera com sobreposição de cobertura |
| 1 | Sem efeito imediato na segurança ou na operação | Equipamento de coleta estatística |

**Passo 2: pontuação de prioridade.** Combina a perda de saúde com a criticidade, em uma escala de 0 a 100:

```
P = (100 − IS) × criticidade / 5
```

**Passo 3: ação recomendada.**

| Pontuação P | Ação | Significado |
|---|---|---|
| menor que 10 | **Monitorar** | Nenhuma intervenção; acompanhar os indicadores |
| 10 a 24,9 | **Inspecionar** | Verificação técnica na próxima ronda |
| 25 a 49,9 | **Programar manutenção** | Abrir ordem de serviço com data definida |
| 50 ou mais | **Priorizar atendimento** | Atender antes dos demais, na próxima janela disponível |

![Matriz de priorização: índice de saúde e criticidade](assets/matriz_priorizacao.png)

**Passo 4: regras de exceção.** Três situações alteram o resultado da pontuação:

| Regra | Condição | Efeito |
|---|---|---|
| E1 | Estado INOPERANTE | Ação mínima "Programar manutenção"; com criticidade 4 ou 5, "Priorizar atendimento" |
| E2 | Indisponibilidade contínua acima do limite de referência do tipo (tabela da seção 2.2) | "Priorizar atendimento" |
| E3 | Tendência de queda do índice de 1,5 ponto por semana ou mais (seção 4.3) | Sobe um nível de ação |

**Exemplos de aplicação: fila de prioridade dos 12 equipamentos simulados**

| # | Ativo | Segmento | Criticidade | IS | Classe | P | Ação recomendada | Exceção |
|---|---|---|---|---|---|---|---|---|
| 1 | CBX-021 | serra sem cobertura celular | 5 | 5,5 | CRÍTICO | 94,5 | **Priorizar atendimento** | E1, E2 |
| 2 | PMV-007 | acesso à serra | 5 | 25,7 | CRÍTICO | 74,2 | **Priorizar atendimento** |  |
| 3 | CFTV-031 | túnel na serra | 5 | 47,0 | CRÍTICO | 53,0 | **Priorizar atendimento** |  |
| 4 | SAT-009 | planalto | 2 | 27,1 | CRÍTICO | 29,2 | **Programar manutenção** |  |
| 5 | PMV-003 | travessia urbana | 4 | 78,2 | ATENÇÃO | 17,4 | **Inspecionar** |  |
| 6 | SCA-002 | serra com neblina | 5 | 83,8 | NORMAL | 16,2 | **Programar manutenção** | E3 |
| 7 | CBX-033 | planalto | 3 | 78,9 | ATENÇÃO | 12,7 | **Inspecionar** |  |
| 8 | CFTV-014 | travessia urbana | 4 | 90,4 | NORMAL | 7,7 | **Monitorar** |  |
| 9 | PMV-011 | planalto | 3 | 92,3 | NORMAL | 4,6 | **Monitorar** |  |
| 10 | SAT-005 | planalto | 2 | 88,5 | NORMAL | 4,6 | **Monitorar** |  |
| 11 | SCA-004 | planalto | 3 | 93,8 | NORMAL | 3,7 | **Monitorar** |  |
| 12 | CFTV-047 | planalto | 2 | 94,8 | NORMAL | 2,1 | **Monitorar** |  |

Três casos mostram como as regras funcionam em conjunto:

- **SAT-009 e CFTV-031.** O SAT-009 tem índice pior (27,1 contra 47,0) e mais alarmes. Mesmo assim, a câmera do túnel vem antes na fila, porque sua criticidade é 5 e a do SAT é 2. É o caso do equipamento com muitos alarmes que não representa o maior risco.
- **SCA-002.** A estação da serra está na classe NORMAL (83,8) e, só pela pontuação, receberia "Inspecionar". Como seu índice cai cerca de 1,7 ponto por semana, a regra E3 eleva a ação para "Programar manutenção". É o caso do equipamento aparentemente estável que está em degradação.
- **CBX-021.** O Callbox da serra está inoperante há 30 horas, acima do limite de 24 horas adotado. As regras E1 e E2 se aplicam e ele ocupa o primeiro lugar da fila.

### 4.3 Tendência e previsão por regressão linear (Opção B, complemento)

Para saber se um equipamento está piorando, acompanhamos o índice de saúde semana a semana e ajustamos uma reta pelo método dos mínimos quadrados, a regressão linear simples estudada no curso [8]:

```
IS(semana) = a × semana + b
```

- **Variável independente (x):** número da semana.
- **Variável dependente (y):** índice de saúde medido naquela semana.
- **Coeficiente a:** variação do índice por semana. Negativo indica degradação.
- **Coeficiente b:** valor estimado da reta na semana zero.

Com a reta, estimamos em quantas semanas o índice cruzará um limite: `semanas = (limite − b) / a`.

| Ativo | Índice nas semanas 1 a 8 | a (pontos por semana) | b | Leitura |
|---|---|---|---|---|
| SCA-002 | 96,1 · 93,7 · 92,5 · 90,1 · 89,2 · 87,0 · 85,6 · 83,8 | -1,71 | 97,5 | Queda acelerada: cruza 80 em cerca de 2 semanas; cruza 50 em cerca de 20 semanas. Aciona a regra E3 |
| PMV-003 | 82,8 · 81,5 · 81,4 · 80,1 · 80,3 · 79,2 · 78,9 · 78,2 | -0,61 | 83,1 | Queda lenta: já está abaixo de 80; cruza 50 em cerca de 46 semanas |
| CFTV-014 | 90,8 · 90,1 · 90,6 · 89,9 · 90,7 · 90,2 · 90,5 · 90,4 | -0,01 | 90,5 | Estável: sem tendência de degradação |

![Evolução semanal do índice de saúde e reta de tendência](assets/tendencia_indice.png)

**Como isso ajuda.** A reta transforma uma sequência de medições em duas informações úteis para o planejamento: a velocidade da degradação e o prazo estimado até um limite. No caso da SCA-002, a manutenção pode ser programada dentro desse prazo, em vez de esperar a falha. A previsão vale para o curto prazo e supõe que a tendência continue; mudanças bruscas, como uma queda de energia, não são previstas pela reta e continuam sendo tratadas pelas regras de exceção.

### 4.4 Conclusões da Frente 3

1. **Condição e criticidade precisam ser combinadas, não somadas.** A multiplicação faz com que um equipamento saudável nunca suba na fila só por ser crítico, e que um equipamento ruim em local pouco crítico não tome a frente de um risco real.
2. **A tendência antecipa a decisão.** Sem ela, a SCA-002 só entraria na fila depois de cruzar o limite de 80.
3. **Regras explícitas garantem rastreabilidade.** Qualquer posição na fila pode ser explicada com quatro valores: índice, criticidade, pontuação e regra de exceção aplicada.

---

## 5. Dados e indicadores do CMA

| Indicador | Como é calculado | Para que serve |
|---|---|---|
| Disponibilidade (30 dias) | Horas em operação / horas previstas | Principal medida de desempenho; mesma lógica do parâmetro contratual [5] |
| Alarmes ponderados (30 dias) | 1 × baixos + 2 × médios + 4 × altos | Medir sintomas, dando mais peso aos graves |
| Falhas (90 dias) | Contagem de eventos com intervenção corretiva | Identificar problemas recorrentes |
| Atraso de preventiva | Dias desde a última preventiva / intervalo previsto | Mostrar risco por falta de manutenção |
| Vida útil consumida | Idade / vida útil esperada | Apoiar o plano de substituição |
| Horas de indisponibilidade atual | Tempo contínuo fora de operação | Comparar com o limite de referência do tipo |
| **Índice de saúde (IS)** | Soma ponderada dos cinco componentes, de 0 a 100 | Resumir a condição do ativo |
| **Classe de condição** | NORMAL, ATENÇÃO ou CRÍTICO | Comunicar a condição de forma simples |
| **Tendência do IS** | Inclinação da reta de regressão, em pontos por semana | Detectar degradação antes do limite |
| **Criticidade operacional** | Nota de 1 a 5 atribuída ao ativo | Representar o impacto da falha no local |
| **Pontuação de prioridade (P)** | (100 − IS) × criticidade / 5 | Ordenar a fila de manutenção |

Fontes de dados previstas: telemetria e alarmes dos equipamentos, registros do CCO, ordens de serviço, inspeções de campo e cadastro de ativos. Nesta Sprint, todos os dados são simulados pela equipe, conforme permitido pelo desafio [1].

---

## 6. Painel operacional

O painel responde, nesta ordem, às perguntas de um gestor: como está o conjunto, quais ativos estão piores, quais estão piorando, onde eles estão e o que fazer primeiro.

![Protótipo visual do painel operacional do CMA](assets/painel_prototipo.png)

*Protótipo visual gerado a partir dos dados simulados. Não é um sistema em funcionamento.*

| Elemento | O que mostra | Decisão que apoia |
|---|---|---|
| Indicadores no topo | Total de ativos, quantidade por classe, disponibilidade e índice médios | Visão geral do dia |
| Comparação dos índices de saúde | Barras ordenadas por índice, coloridas pela classe, com os limites 50 e 80 | Identificar rapidamente os piores ativos |
| Tendência do índice | Série semanal de cada ativo com a reta de regressão e a projeção | Ver quem está piorando e em quanto tempo cruza um limite |
| Localização dos ativos | Posição por km, com o tipo (forma) e a classe (cor), e os trechos críticos destacados | Agrupar atendimentos por região e enxergar concentração de problemas em trechos críticos |
| Fila de prioridade | Ativos ordenados pela pontuação, com a ação recomendada | Definir a ordem de atendimento |

Funcionalidades previstas: filtro por tipo, segmento e classe; detalhe do ativo com os cinco componentes do índice e o histórico de eventos; explicação da recomendação (dados, regra e resultado); e exportação da fila para a equipe de manutenção. Na versão final, a localização será apresentada em mapa, com as coordenadas do cadastro.

---

## 7. Papel da análise computacional e da Inteligência Artificial

**Análise computacional.** A maior parte do CMA é formada por algoritmos determinísticos: estruturas de dados para organizar cadastro e histórico, repetições e funções para calcular indicadores, condicionais para classificar e ordenação para montar a fila. Essa escolha é intencional. Regras explícitas produzem sempre o mesmo resultado para os mesmos dados e podem ser auditadas, o que atende à exigência de decisões rastreáveis.

**Inteligência Artificial.** A IA entra onde as regras fixas não alcançam:

| Uso | Etapa | Como funciona |
|---|---|---|
| Previsão de tendência | Sprint 2 | Regressão linear simples: o modelo aprende os coeficientes da reta a partir do histórico do índice e projeta os próximos valores. É a forma mais simples de aprendizado supervisionado |
| Calibração dos pesos | Etapas futuras | Com histórico real de falhas, comparar quais componentes melhor antecipam uma falha e ajustar os pesos do índice |
| Detecção de anomalias | Etapas futuras | Identificar comportamentos fora do padrão de cada ativo, como um sensor que para de variar, sem depender de limites fixos |
| Análise de imagens | Hipótese a investigar | A Motiva já usa câmeras conectadas a sistemas de IA para identificar situações de risco na pista [4]. A mesma abordagem poderia avaliar a qualidade da imagem da própria câmera |

**Limites que adotamos.** A IA apoia a decisão, mas não a substitui: a recomendação final é sempre explicável pelas regras, e a decisão de intervir é do gestor. Modelos mais complexos só fazem sentido depois que houver dados reais suficientes; antes disso, um modelo simples e compreensível é mais confiável que um sofisticado e sem validação.

---

## 8. Plano para a Sprint 2

**Objetivo:** transformar a proposta em um protótipo funcional em Python, que leia os dados, calcule os indicadores, gere a fila de prioridade e apresente os resultados.

| Ordem | Funcionalidade | Entrega |
|---|---|---|
| 1 | Cadastro e histórico | Leitura de arquivos, cadastro em dicionário por ID, histórico em listas de eventos, validação dos registros |
| 2 | Motor de indicadores | Cálculo de disponibilidade, alarmes ponderados, falhas e atraso a partir dos eventos, e do índice de saúde |
| 3 | Classificação e priorização | Classes, pontuação, regras de exceção, fila ordenada e registro de cada decisão |
| 4 | Tendência | Série semanal do índice por ativo, regressão linear e previsão de cruzamento dos limites |
| 5 | Painel | Comparação de índices, tendência, localização dos ativos e fila de prioridade |
| 6 | Testes com cenários | Conjuntos simulados de operação normal, degradação e condição crítica para validar regras e ajustar pesos |

A sequência segue a dependência entre as camadas da arquitetura: cada etapa usa o resultado da anterior, e o painel só é construído quando os cálculos estiverem validados.

**Tecnologias escolhidas**

| Tecnologia | Uso | Motivo |
|---|---|---|
| Python 3 | Toda a lógica do sistema | Linguagem do curso; o experimento desta Sprint já está nela |
| Arquivos CSV e JSON | Entrada de cadastro e eventos | Formato simples, próximo das planilhas citadas no desafio |
| SQLite | Armazenamento do histórico, se o volume exigir | Banco em arquivo único, sem servidor |
| Matplotlib | Gráficos de comparação e tendência | Já usada nas figuras deste documento |
| Painel web em Python | Apresentação interativa | Ferramenta a definir no início da Sprint 2, com preferência por uma solução que não exija desenvolvimento de front-end |
| Git e GitHub | Versionamento e entrega | Exigência do desafio |

---

## 9. Decisões da equipe e limitações

| Decisão | Alternativa considerada | Motivo da escolha |
|---|---|---|
| Índice por soma ponderada de componentes normalizados | Usar apenas disponibilidade ou apenas contagem de alarmes | Um único dado não separa sintoma de risco; a soma ponderada é simples de explicar e de auditar |
| Limites de classe em 80 e 50 | Limites diferentes por tipo de equipamento | Uma escala única facilita a leitura do painel; a diferença entre tipos é tratada pela criticidade e pelos limites de indisponibilidade |
| Prioridade por multiplicação (perda de saúde × criticidade) | Somar condição e criticidade | Na soma, um ativo saudável em local crítico subiria na fila sem necessidade |
| Criticidade como atributo do ativo, de 1 a 5 | Criticidade fixa por tipo de equipamento | O mesmo tipo tem importâncias diferentes conforme o trecho |
| Regras explícitas com exceções | Modelo de aprendizado de máquina para priorizar | Sem dados reais não há como treinar nem validar um modelo; regras garantem rastreabilidade |
| Regressão linear simples para a tendência | Modelos de séries temporais | Conteúdo já estudado no curso, suficiente para o curto prazo e fácil de interpretar |

**Limitações desta Sprint**

- **Todos os dados são simulados.** Os valores foram criados pela equipe para serem coerentes com o funcionamento dos equipamentos, mas não representam ativos reais da Motiva.
- **Pesos e limites são hipóteses.** Os pesos do índice, os limites de classe e as faixas de prioridade precisam ser calibrados com histórico real.
- **A referência regulatória é de um contrato específico.** Usamos o PER da BR-381 por ser um documento público e recente; os contratos das concessões da Motiva podem ter parâmetros diferentes.
- **O Callbox não aparece nessa referência.** O limite de 24 horas adotado para ele é uma hipótese da equipe.
- **A vida útil por tipo de equipamento é estimada.** Os valores usados na simulação (8 a 12 anos) devem ser substituídos pelos dados dos fabricantes.

---

## 10. Como reproduzir os cálculos

Os números das tabelas deste documento foram gerados pelo experimento em Python, que usa apenas a biblioteca padrão.

```bash
git clone https://github.com/jean-fiap/FIAP-Challenge-Motiva-Sprint1.git
cd FIAP-Challenge-Motiva-Sprint1
python3 experimentos/cma_prototipo.py
```

Saída:

```
CMA | fila de prioridade de manutenção (dados simulados)

Ativo       km Crit.  Índice Classe   Prior.  Ação recomendada
CBX-021     75     5     5.5 CRÍTICO    94.5  Priorizar atendimento  (equipamento inoperante; indisponibilidade acima do limite de referência)
PMV-007     58     5    25.7 CRÍTICO    74.2  Priorizar atendimento
CFTV-031    72     5    47.0 CRÍTICO    53.0  Priorizar atendimento
SAT-009     88     2    27.1 CRÍTICO    29.2  Programar manutenção
PMV-003     18     4    78.2 ATENÇÃO    17.4  Inspecionar
SCA-002     66     5    83.8 NORMAL     16.2  Programar manutenção  (tendência de queda do índice)
CBX-033     95     3    78.9 ATENÇÃO    12.7  Inspecionar
CFTV-014     8     4    90.4 NORMAL      7.7  Monitorar
PMV-011    110     3    92.3 NORMAL      4.6  Monitorar
SAT-005     25     2    88.5 NORMAL      4.6  Monitorar
SCA-004     40     3    93.8 NORMAL      3.7  Monitorar
CFTV-047   101     2    94.8 NORMAL      2.1  Monitorar
```

**Estrutura do repositório**

```
FIAP-Challenge-Motiva-Sprint1/
├── README.md                          # este documento
├── assets/                            # diagramas e figuras
│   ├── arquitetura.png
│   ├── fluxograma_classificacao.png
│   ├── matriz_priorizacao.png
│   ├── tendencia_indice.png
│   └── painel_prototipo.png
├── dados/
│   ├── ativos_simulados.csv           # 12 equipamentos simulados
│   └── historico_is_semanal.csv       # índice semanal de 3 equipamentos
└── experimentos/
    └── cma_prototipo.py               # cálculo do índice, classificação, prioridade e tendência
```

---

## Referências

[1] FIAP; MOTIVA. **Enterprise Challenge 2026, Motiva + FIAP: Sprint 1.** Enunciado da atividade na plataforma FIAP ON, 2026.

[2] MOTIVA. **About Motiva.** Página institucional. Disponível em: <https://www.motiva.com.br/en/about-the-group/>. Acesso em: 4 dez. 2026.

[3] MOTIVA. **Highways.** Página institucional. Disponível em: <https://www.motiva.com.br/en/business/highways/>. Acesso em: 4 dez. 2026.

[4] CNN BRASIL. **Tecnologia e resiliência garantem segurança nas estradas.** Conteúdo de marca da Motiva, 14 ago. 2025. Disponível em: <https://www.cnnbrasil.com.br/branded-content/nacional/tecnologia-e-resiliencia-garantem-seguranca-nas-estradas/>. Acesso em: 4 dez. 2026.

[5] AGÊNCIA NACIONAL DE TRANSPORTES TERRESTRES (ANTT). **Programa de Exploração da Rodovia (PER), Volume I: Sistema Rodoviário. Concessão Rodoviária BR-381/MG/SP.** 2025. Itens 3.4.2 (sistemas de controle e monitoração de tráfego), 3.4.4.4 (chamada de emergência) e 3.4.12 (disponibilidade de equipamentos e sistemas). Disponível em: <https://www.gov.br/antt/pt-br/assuntos/rodovias/reestruturacao-de-contratos-de-concessao/Fernao-dias/processo%20competitivo/edital-e-anexos/programa-de-exploracao-da-rodovia-per-volume-i>. Acesso em: 4 dez. 2026.

[6] ALVES, Marília. **Manutenção: conceito, tipos e como aplicar [Guia Completo].** Blog Produttivo, 24 jul. 2025. Disponível em: <https://www.produttivo.com.br/blog/tipos-de-manutencao-quais-suas-diferencas>. Acesso em: 4 dez. 2026.

[7] ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS (ABNT). **NBR 5462: Confiabilidade e mantenabilidade.** Rio de Janeiro, 1994. Norma citada em [6]; não consultada diretamente.

[8] FIAP. **Material didático das Fases 1 a 3 do curso:** lógica e algoritmos, estruturas de dados, busca e ordenação, modelagem de funções e regressão linear simples. Plataforma FIAP ON, 2026.
