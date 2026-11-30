# Campus Achados Mobile Edition — Documentação

Documentação de **Engenharia e Qualidade de Software** do projeto **Campus Achados**, um aplicativo mobile para registrar, consultar e devolver objetos perdidos e encontrados dentro do campus.

> **Esta branch (`main`) contém apenas a documentação.**
> O código-fonte (backend Django e aplicativo Flutter) está na branch [`master`](https://github.com/kronospe/ProjetoIntegrador1024/tree/master).

| | |
|---|---|
| **Projeto** | Projeto Integrador — Campus Achados |
| **Turma** | ADSM04A |
| **Grupo** | Arthur Henrique Souza Barros, Guilherme Pereira dos Santos |
| **Disciplinas** | Programação para Dispositivos Móveis · Redes de Computadores (Cloud Computing) · Engenharia e Qualidade de Software |

---

## Sumário
1. [Visão geral do produto](#visão-geral-do-produto)
2. [Estrutura da branch](#estrutura-da-branch)
3. [Guia de leitura](#guia-de-leitura)
4. [Requisitos](#requisitos)
5. [Modelagem](#modelagem)
6. [Arquitetura e decisões](#arquitetura-e-decisões)
7. [Qualidade e testes](#qualidade-e-testes)
8. [Rastreabilidade](#rastreabilidade)
9. [Evidências de execução](#evidências-de-execução)
10. [Documentação × implementação](#documentação--implementação)
11. [Convenções](#convenções)
12. [Pendências](#pendências)

---

## Visão geral do produto

O Campus Achados resolve um problema comum: quem perde algo no campus recorre a grupos de mensagem, e quem acha um objeto não sabe como localizar o dono. O sistema permite:

- **cadastrar** objetos encontrados e perdidos (descrição, categoria, local, data e foto);
- **consultar, pesquisar e filtrar** os objetos registrados;
- **solicitar a devolução** de um objeto encontrado, enviando uma comprovação de posse;
- **analisar a solicitação**: quem cadastrou o objeto aprova ou rejeita e, só após a aprovação, o contato é liberado.

Há um único tipo de usuário, que alterna entre dois papéis: **quem perdeu** e **quem encontrou**.

## Estrutura da branch

```
.
├── README.md
├── docs/
│   ├── requisitos-funcionais.md             # RF-01 a RF-10, com critérios de aceite
│   ├── requisitos-nao-funcionais.md         # RNF-01 a RNF-08 (ISO/IEC 25010)
│   ├── historias-de-usuario.md              # US-01 a US-08
│   ├── regras-negocio-dominio-restricoes.md # RN, RD e RS
│   ├── arquitetura.md                       # atributos críticos, diagramas C4, estilo
│   ├── plano-de-testes.md
│   ├── casos-de-teste.md                    # CT-01 a CT-25 e CT-NF-01 a CT-NF-09
│   ├── metricas.md
│   ├── rastreabilidade.md                   # RF → US → UC → API → teste
│   ├── adr/
│   │   ├── 0001-estilo-arquitetural-monolito-modular.md
│   │   ├── 0002-banco-de-dados-relacional-postgresql.md
│   │   └── 06-modelo-dados-der.puml         # DER (PlantUML)
│   └── modelos/
│       ├── 01-casos-de-uso.puml
│       ├── 02-descricao-uc-solicitar-devolucao.md
│       ├── 03-modelo-dominio.puml
│       ├── 04-sequencia-solicitar-devolucao.puml
│       ├── 05-estados-objeto.puml
│       └── img/                             # PNGs exportados dos diagramas
└── teste/                                   # evidências da execução (vídeo e log)
```

## Guia de leitura

Ordem sugerida para quem está conhecendo o projeto:

| # | Documento | Para quê |
|---|---|---|
| 1 | [Histórias de usuário](docs/historias-de-usuario.md) | O que cada usuário quer fazer |
| 2 | [Requisitos funcionais](docs/requisitos-funcionais.md) | O que o sistema faz, com critérios de aceite |
| 3 | [Requisitos não funcionais](docs/requisitos-nao-funcionais.md) | Como o sistema deve se comportar (desempenho, segurança etc.) |
| 4 | [Regras de negócio, domínio e restrições](docs/regras-negocio-dominio-restricoes.md) | Regras que o sistema precisa respeitar |
| 5 | [Modelagem](docs/modelos/) | Casos de uso, domínio, sequência e estados |
| 6 | [Arquitetura](docs/arquitetura.md) e [ADRs](docs/adr/) | Como o sistema é organizado e por quê |
| 7 | [Plano](docs/plano-de-testes.md), [casos](docs/casos-de-teste.md) e [métricas](docs/metricas.md) | Como a qualidade é verificada |
| 8 | [Rastreabilidade](docs/rastreabilidade.md) | Liga requisito, modelagem, API e teste |

## Requisitos

### Funcionais

| ID | Requisito | Prioridade | História |
|---|---|---|---|
| RF-01 | Cadastrar objeto encontrado | Must | US-01 |
| RF-02 | Cadastrar objeto perdido | Must | US-05 |
| RF-03 | Consultar objetos | Must | US-02 |
| RF-04 | Solicitar devolução | Must | US-04 |
| RF-05 | Pesquisar por palavra-chave | Should | US-03 |
| RF-06 | Filtrar por categoria, local e data | Should | US-03 |
| RF-07 ‡ | Registrar e acompanhar status das solicitações | Must | US-04 |
| RF-08 ‡ | Notificar o responsável pelo cadastro | Could | US-08 |
| RF-09 ‡ | Autenticar usuário | Must | US-06 |
| RF-10 ‡ | Analisar solicitação de devolução (aprovar/rejeitar) | Must | US-07 |

Os critérios de aceite de cada requisito (formato *Dado / Quando / Então*) estão em [`requisitos-funcionais.md`](docs/requisitos-funcionais.md).

### Não funcionais (ISO/IEC 25010)

| ID | Atributo | Meta |
|---|---|---|
| RNF-01 | Desempenho | Listagem e busca com p95 ≤ 2 s, com 5.000 objetos, em 4G |
| RNF-02 | Disponibilidade | ≥ 99% de uptime mensal |
| RNF-03 | Escalabilidade | 500 a 5.000 usuários; p95 ≤ 2 s a 50 req/s |
| RNF-04 | Segurança e privacidade | Endpoints autenticados, senhas com hash, contato só após aprovação, 0 vulnerabilidades altas ou críticas |
| RNF-05 | Usabilidade | Cadastro de objeto encontrado em ≤ 60 s para ≥ 90% dos participantes |
| RNF-06 | Manutenibilidade | Sem dependência cíclica; cobertura ≥ 70% nas regras de negócio |
| RNF-07 | Portabilidade | Android e iOS a partir de uma base de código |
| RNF-08 | Recuperabilidade | Backup diário com restauração testada; reenvio de notificações |

### Regras de negócio em destaque

- A comprovação de posse só pode ser vista pelo responsável pelo objeto e pela operação (RN-01).
- Toda solicitação nasce `PENDENTE` (RN-03); com uma solicitação em análise, o objeto fica indisponível (RN-06).
- Só o cadastrante (ou a operação) aprova ou rejeita (RN-08).
- O contato do cadastrante só é liberado após a aprovação (RN-10).
- Coleta mínima de dados pessoais, alinhada à LGPD (RD-01).

## Modelagem

**Casos de uso** — [`01-casos-de-uso.puml`](docs/modelos/01-casos-de-uso.puml)

![Casos de uso](docs/modelos/img/01-casos-de-uso.png)

**Descrição do UC-04 — Solicitar devolução** (caso de uso mais crítico, com fluxos principal, alternativos e de exceção): [`02-descricao-uc-solicitar-devolucao.md`](docs/modelos/02-descricao-uc-solicitar-devolucao.md)

**Modelo de domínio** — [`03-modelo-dominio.puml`](docs/modelos/03-modelo-dominio.puml)

![Modelo de domínio](docs/modelos/img/03-modelo-dominio.png)

**Sequência: solicitar devolução** — [`04-sequencia-solicitar-devolucao.puml`](docs/modelos/04-sequencia-solicitar-devolucao.puml)

![Sequência](docs/modelos/img/04-sequencia-solicitar-devolucao.png)

**Ciclo de vida do objeto** — [`05-estados-objeto.puml`](docs/modelos/05-estados-objeto.puml)

![Estados do objeto](docs/modelos/img/05-estados-objeto.png)

**Modelo de dados (DER)** — [`06-modelo-dados-der.puml`](docs/adr/06-modelo-dados-der.puml)

> Os arquivos `.puml` são PlantUML (renderize com a extensão do VS Code, o plugin do IntelliJ ou o site plantuml.com). As imagens em `docs/modelos/img/` são as versões exportadas.

## Arquitetura e decisões

**Estilo escolhido:** cliente-servidor com **monólito modular** em camadas, exposto por **API REST** (HTTPS/JSON). Os módulos internos são Autenticação, Objetos, Busca, Devoluções e Notificações.

**Atributos de qualidade críticos** (detalhados em [`arquitetura.md`](docs/arquitetura.md)): desempenho, disponibilidade, escalabilidade, segurança e privacidade, e usabilidade. O documento traz também os diagramas **C4** (contexto e contêineres, em Mermaid, renderizados pelo GitHub) e a tabela que liga cada atributo à decisão arquitetural e ao teste que a verifica.

| ADR | Decisão | Status |
|---|---|---|
| [ADR-0001](docs/adr/0001-estilo-arquitetural-monolito-modular.md) | Adotar monólito modular com API REST (alternativa descartada: microsserviços) | Aceito |
| [ADR-0002](docs/adr/0002-banco-de-dados-relacional-postgresql.md) | Usar PostgreSQL como banco principal (alternativas descartadas: MongoDB, Firebase/Firestore, SQLite) | Aceito |

## Qualidade e testes

| Documento | Conteúdo |
|---|---|
| [Plano de testes](docs/plano-de-testes.md) | Escopo, níveis (unitário, integração, API, desempenho, segurança, usabilidade, disponibilidade), ambiente, critérios de entrada e saída, papéis e riscos |
| [Casos de teste](docs/casos-de-teste.md) | 25 casos funcionais (CT-01 a CT-25) e 9 não funcionais (CT-NF-01 a CT-NF-09), com colunas **Resultado** e **Evidência** |
| [Métricas](docs/metricas.md) | Latência p95, uptime, endpoints sem token, vulnerabilidades, tempo de cadastro, cobertura e defeitos críticos |

**Critério de saída:** 100% dos casos *Must* aprovados, ≥ 90% dos *Should*, nenhum defeito crítico aberto e as métricas atingidas.

## Rastreabilidade

[`rastreabilidade.md`](docs/rastreabilidade.md) liga, para cada requisito, a **história**, o **caso de uso ou diagrama**, as **entidades**, o **endpoint**, o **módulo**, o **código** e os **casos de teste**. Uma segunda tabela liga cada RNF à decisão arquitetural e ao teste que o verifica.

## Evidências de execução

A pasta [`teste/`](teste/) guarda o registro de uma execução real do sistema, em 29/11/2026:

| Arquivo | Conteúdo |
|---|---|
| `2026-11-29 12-31-36.mp4` | Gravação de tela do aplicativo em uso |
| `[29Nov2026 123025] POST apiauthcada.txt` | Log do servidor com as requisições da sessão |

O log registra, entre outras, estas operações bem-sucedidas: cadastro de usuário (`POST /api/auth/cadastro/` → 201), atualização de perfil (`PUT /api/perfil/` → 200), criação de itens (`POST /api/itens/` → 201), detalhe (`GET /api/itens/1/` → 200), listagem paginada com filtros de situação e local (`GET /api/itens/?page=1&situacao=...&local=...` → 200) e reivindicação de item (`POST /api/itens/1/reivindicar/` → 201). Elas se relacionam com os casos CT-01, CT-04, CT-06, CT-07, CT-08, CT-14, CT-15, CT-20 e CT-23 a CT-25, ainda a preencher na tabela de resultados.

## Documentação × implementação

O código desta documentação está na branch [`master`](https://github.com/kronospe/ProjetoIntegrador1024/tree/master) (Django REST Framework + Flutter). Os documentos usam a linguagem do domínio e uma stack **sugerida**; a implementação usa outros nomes em alguns pontos.

**Correspondência de termos**

| Documentação | Implementação |
|---|---|
| Objeto | Item (`/api/itens/`) |
| Solicitação de devolução | Reivindicação (`/api/itens/<id>/reivindicar/`) |
| `PERDIDO` / `ENCONTRADO` | situação do item: `perdido` / `encontrado` |
| `EM_DEVOLUCAO` / `DEVOLVIDO` | status do item: `reivindicado` / `entregue` |
| `PENDENTE` / `APROVADA` / `REJEITADA` | `pendente` / `aprovada` / `recusada` |
| Aprovar ou rejeitar (`PATCH /solicitacoes/{id}`) | `POST /api/itens/<id>/decidir/` |
| Login e cadastro (`/auth/login`, `/auth/cadastro`) | `/api/auth/login/`, `/api/auth/cadastro/` |

**Status dos requisitos funcionais na implementação**

| RF | Situação | Observação |
|---|---|---|
| RF-01 Cadastrar encontrado | Implementado | A foto é opcional (a RN-05 exige ao menos uma) |
| RF-02 Cadastrar perdido | Implementado | |
| RF-03 Consultar objetos | Implementado | Lista paginada e detalhe sem contato do cadastrante; a lista é pública (sem login) |
| RF-04 Solicitar devolução | Implementado | Exige prova de posse; o item passa a `reivindicado` |
| RF-05 Pesquisar por palavra-chave | Implementado | Busca pelo nome do item |
| RF-06 Filtrar por categoria, local e data | Parcial | Filtros por situação e local; categoria e data ainda não |
| RF-07 Acompanhar status | Parcial | Status visível no detalhe e em "Meus itens"; sem lista própria de solicitações enviadas |
| RF-08 Notificar o responsável | Não implementado | Sem notificação push |
| RF-09 Autenticar usuário | Implementado | JWT, com mensagem genérica em credenciais inválidas |
| RF-10 Analisar solicitação | Implementado | Só o dono (ou a equipe) aprova ou recusa; contato liberado após a aprovação |

**Diferenças de stack em relação ao sugerido nos documentos**

| Documentação | Implementação |
|---|---|
| Node.js / NestJS (sugestão) | Python / Django REST Framework |
| Jest e Supertest | Testes do Django (`manage.py test`, 36 testes) |
| PostgreSQL (ADR-0002) | SQLite por padrão em desenvolvimento; PostgreSQL suportado |
| Fotos em object storage compatível com S3 | Pasta `media/` do servidor |
| Senhas com bcrypt | Hash padrão do Django (PBKDF2) |
| Serviço de push, `/saude`, backup e contêiner | Não implementados |

## Convenções

- **IDs:** `RF` (funcional), `RNF` (não funcional), `US` (história), `UC` (caso de uso), `RN` (regra de negócio), `RD` (requisito de domínio), `RS` (restrição), `CT` (caso de teste), `ADR` (decisão arquitetural).
- **Prioridade:** MoSCoW (*Must*, *Should*, *Could*, *Won't*).
- **‡** marca itens **derivados** dos diagramas e dos casos de uso, que precisam ser validados pelo grupo.
- **Diagramas:** C4 em Mermaid (renderizado pelo GitHub); UML e DER em PlantUML.
