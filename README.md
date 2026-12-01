# CampusAchados

Sistema de **achados e perdidos para campus universitário**. Alunos cadastram itens perdidos ou encontrados, buscam por nome, local e situação, e **reivindicam** a devolução de um item enviando uma prova de que ele é seu. Quem cadastrou o item analisa a prova e aprova ou recusa; só depois da aprovação o contato é liberado.

> **Projeto Integrador** — Turma **ADSM04A**
> Integrantes: Arthur Henrique Souza Barros e Guilherme Pereira dos Santos.
> Disciplinas integradas: Programação para Dispositivos Móveis · Redes de Computadores (Cloud Computing) · Engenharia e Qualidade de Software.

O repositório tem duas branches:

| Branch | Conteúdo | Link |
|---|---|---|
| [`master`](https://github.com/kronospe/ProjetoIntegrador1024/tree/master) | **Código**: API REST e site (Django) e aplicativo (Flutter) | `achados_campus/backend` e `achados_campus/mobile` |
| [`main`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main) | **Documentação** de Engenharia e Qualidade de Software e evidências de teste | `docs/` e `teste/` |

---

## Sumário
1. [Visão geral e funcionalidades](#visão-geral-e-funcionalidades)
2. [Arquitetura](#arquitetura)
3. [Estrutura do repositório](#estrutura-do-repositório)
4. [Pré-requisitos](#pré-requisitos)
5. [Rodando o backend](#rodando-o-backend)
6. [Rodando o app Flutter](#rodando-o-app-flutter)
7. [Variáveis de ambiente](#variáveis-de-ambiente)
8. [API](#api)
9. [Regras de negócio](#regras-de-negócio)
10. [Documentação de engenharia](#documentação-de-engenharia)
11. [Qualidade e testes](#qualidade-e-testes)
12. [Documentação × implementação](#documentação--implementação)
13. [Protocolos de rede utilizados](#protocolos-de-rede-utilizados)
14. [Solução de problemas](#solução-de-problemas)
15. [Limitações conhecidas](#limitações-conhecidas)
16. [Segurança](#segurança)
17. [Convenções](#convenções)
18. [Pendências](#pendências)

---

## Visão geral e funcionalidades

Quem perde algo no campus recorre a grupos de mensagem, e quem acha um objeto não sabe como localizar o dono. O sistema centraliza o registro e a devolução. Há um único tipo de usuário, que alterna entre dois papéis: **quem perdeu** e **quem encontrou**.

**Aplicativo (Flutter)**
- Cadastro e login com e-mail e senha (cadastro com nome, telefone, matrícula e curso).
- Lista de itens com busca por nome, filtro por situação (perdido/encontrado) e por local, rolagem infinita e atualização por arrastar.
- Cadastro e edição de itens com foto (câmera ou galeria) e categoria, incluindo a opção **Outros**.
- Reivindicação de itens com prova de propriedade; o dono aprova ou recusa pelo app.
- Após a aprovação, o contato da outra parte é liberado, com botão **Abrir no WhatsApp**.
- Perfil com modo de visualização e de edição, avatar em emoji e telefone com máscara.
- Assistente (chatbot por regras) para dúvidas sobre o uso do sistema.
- Visitantes podem navegar pela lista e pelos detalhes sem entrar.

**Site (Django)**
- Mesmas funções principais do app, em páginas HTML, incluindo aprovação e recusa de reivindicações.
- Painel administrativo em `/admin/`.

## Arquitetura

```
 App Flutter ─────┐
                  │  HTTP · JSON · JWT
 Site (HTML) ─────┼──────────────►  Django + DRF  ──────►  Banco local (SQLite ou PostgreSQL)
                                         │
                                         └──────────────►  Fotos na pasta backend/media/
```

- **Estilo:** cliente-servidor com **monólito modular** em camadas, exposto por **API REST** (JSON). Módulos: Autenticação, Objetos, Busca, Devoluções e Notificações (este último não implementado).
- O app e o site usam as mesmas regras, concentradas em `entidades/services.py`.
- A autenticação do app usa **JWT** (token de acesso de 1 hora, renovado automaticamente com o token de refresh de 30 dias).
- As fotos são validadas, giradas conforme o EXIF, limitadas a 1280 px e convertidas para JPEG no servidor.
- As decisões arquiteturais estão registradas em [ADR-0001](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/adr/0001-estilo-arquitetural-monolito-modular.md) (monólito modular) e [ADR-0002](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/adr/0002-banco-de-dados-relacional-postgresql.md) (banco relacional PostgreSQL).

**Principais bibliotecas**

| Camada | Bibliotecas |
|---|---|
| Backend | Django 6.0, Django REST Framework, Simple JWT, django-cors-headers, Pillow, RapidFuzz, psycopg2 |
| App | flutter_riverpod, go_router, dio, flutter_secure_storage, image_picker, url_launcher, material_ui |

## Estrutura do repositório

**Branch `master` (código)**

```
achados_campus/
├── backend/
│   ├── config/                 # settings, urls, wsgi/asgi
│   ├── entidades/
│   │   ├── api/                # serializers, views e urls da API REST
│   │   ├── templates/          # páginas do site
│   │   ├── static/             # CSS e JS do site
│   │   ├── models.py           # Aluno, Item, Reivindicacao
│   │   ├── services.py         # regras de negócio compartilhadas (site + API)
│   │   ├── imagens.py          # tratamento das fotos
│   │   ├── chatbot.py          # base de conhecimento do assistente
│   │   ├── tests.py            # 36 testes de unidade e integração
│   │   └── tests_casos.py      # 31 testes que executam os casos de teste documentados
│   ├── scripts/
│   │   ├── verificar_ciclos.py     # CT-NF-07: dependências cíclicas
│   │   └── testar_restauracao.py   # CT-NF-09: backup e restauração
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
└── mobile/
    ├── lib/
    │   ├── main.dart, router.dart
    │   ├── core/               # tema, URL da API, formatação, telefone
    │   ├── models/             # Usuario, Item, Reivindicacao, Opcoes
    │   ├── services/           # Dio + JWT, Api, tratamento de erros
    │   ├── state/              # providers (Riverpod)
    │   ├── screens/            # telas
    │   └── widgets/            # componentes compartilhados
    ├── test/
    └── pubspec.yaml
```

**Branch `main` (documentação)**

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
│   ├── casos-de-teste.md                    # CT-01 a CT-25 e CT-NF-01 a CT-NF-09, com resultados
│   ├── metricas.md
│   ├── rastreabilidade.md                   # RF → US → UC → API → código → teste
│   ├── adr/                                 # decisões arquiteturais e DER
│   └── modelos/                             # casos de uso, domínio, sequência, estados (+ img/)
└── teste/
    ├── 2026-11-29 12-31-36.mp4              # gravação de tela do app em uso
    ├── [29Nov2026 123025] POST apiauthcada.txt   # log da sessão real
    └── evidencias/                          # saídas das execuções dos testes (30/11/2026)
```

## Pré-requisitos

| Para | Precisa de |
|---|---|
| Backend | **Python 3.12 ou superior** |
| App | **Flutter 3.47 ou superior** (o app usa o pacote `material_ui`) e Android Studio (emulador) ou o Chrome |
| Banco | Nada além do Python: o padrão é **SQLite**. PostgreSQL local é opcional |

## Rodando o backend

```bash
cd achados_campus/backend

python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

copy .env.example .env            # Linux/Mac: cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

- Site: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`
- API: `http://127.0.0.1:8000/api/opcoes/` (deve devolver um JSON)

**Banco de dados.** Com as variáveis `DB_*` vazias, o projeto usa **SQLite** (arquivo `db.sqlite3` na pasta do backend), sem nenhuma instalação. As fotos ficam em `backend/media/`.

**PostgreSQL local (opcional).** Crie o banco e preencha no `.env`:

```env
DB_NAME=achados_campus
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_PORT=5432
```

Depois rode `python manage.py migrate` de novo.

## Rodando o app Flutter

```bash
cd achados_campus/mobile

# só na primeira vez, se as pastas android/ e web/ não existirem:
flutter create . --project-name achados_campus --org br.edu.campus

flutter pub get
```

Rode apontando para o servidor local (o backend precisa estar ligado). O endereço depende de onde o app executa:

| Onde o app roda | Comando |
|---|---|
| Emulador Android | `flutter run` (usa `http://10.0.2.2:8000` por padrão) |
| Chrome | `flutter run -d chrome --dart-define=API_BASE_URL=http://localhost:8000` |
| Celular físico (mesmo Wi-Fi do PC) | `flutter run --dart-define=API_BASE_URL=http://IP_DO_PC:8000` |

Use a URL **sem `/` no final e sem `/api`**. Para fixar a URL no código, altere o `defaultValue` em `mobile/lib/core/config.dart`.

**Celular físico:** inicie o servidor com `0.0.0.0:8000` (como acima), coloque o IP do PC em `ALLOWED_HOSTS` no `.env` (exemplo: `ALLOWED_HOSTS=localhost,127.0.0.1,10.0.2.2,192.168.0.10`) e libere a porta 8000 no firewall do Windows se ele perguntar.

**Ajustes de plataforma**
- **Android (HTTP em desenvolvimento):** em `android/app/src/main/AndroidManifest.xml`, na tag `<application>`, adicione `android:usesCleartextTraffic="true"`. Confira também que existe `<uses-permission android:name="android.permission.INTERNET"/>`.
- **iOS:** em `ios/Runner/Info.plist`, adicione `NSCameraUsageDescription` e `NSPhotoLibraryUsageDescription`.
- **Web (Chrome):** com `DEBUG=True` (padrão do `.env.example`) o CORS já está liberado.

**Gerar o APK:**

```bash
flutter build apk --release --dart-define=API_BASE_URL=http://IP_DO_PC:8000
```

O arquivo sai em `build/app/outputs/flutter-apk/app-release.apk`. O celular só alcança o servidor enquanto o PC estiver ligado e na mesma rede.

## Variáveis de ambiente

Arquivo `backend/.env`. **Nunca** versione o `.env`.

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave secreta do Django |
| `DEBUG` | `True` em desenvolvimento |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula (padrão: `localhost,127.0.0.1,10.0.2.2`) |
| `CORS_ALLOWED_ORIGINS` | Origens liberadas para o app na web, se `DEBUG=False` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL local (opcional). Vazias = SQLite |

## API

Base: `/api/`. Autenticação: cabeçalho `Authorization: Bearer <access>`.

| Método | Rota | Descrição |
|---|---|---|
| POST | `auth/cadastro/` | `{nome, email, senha, confirmar_senha, telefone, matricula, curso}` → tokens e usuário |
| POST | `auth/login/` | `{email, senha}` → `{access, refresh, usuario}` |
| POST | `auth/refresh/` | `{refresh}` → novo `access` |
| GET / PUT | `perfil/` | Perfil do aluno |
| GET | `opcoes/` | Cursos, locais, situações, categorias e sugestões do chatbot |
| GET | `itens/` | Lista paginada. Filtros: `q`, `situacao`, `local`, `status`, `meus=1`, `page` |
| POST | `itens/` | Cria item (multipart, com foto opcional) |
| GET / PATCH / DELETE | `itens/<id>/` | Detalhe, edição e exclusão (só o dono ou a equipe) |
| POST | `itens/<id>/reivindicar/` | `{descricao_prova}` |
| POST | `itens/<id>/decidir/` | `{decisao: "aprovada" \| "recusada"}` (só o dono ou a equipe) |
| POST | `chatbot/` | `{mensagem}` → `{resposta}` |

**Códigos de status usados:** 200, 201, 204, 400 (dados inválidos), 401 (não autenticado), 403 (sem permissão), 404, 409 (conflito) e 429 (limite de requisições).

## Regras de negócio

As regras abaixo combinam o que a [documentação](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/regras-negocio-dominio-restricoes.md) define (entre parênteses, o ID da regra) e o que o código implementa.

- Por padrão, a lista mostra só itens **ativos**. O dono vê todos os seus itens em `meus=1`.
- A **prova de posse** só aparece para o dono do item, o requerente e a equipe (RN-01).
- Toda reivindicação nasce `pendente` (RN-03). Com uma reivindicação em análise, o item fica indisponível (RN-06).
- O **status** do item (`ativo`, `reivindicado`, `entregue`) só muda por meio de reivindicações; o cliente não consegue defini-lo.
- Ninguém reivindica o próprio item. Só pode existir **uma reivindicação ativa** (pendente ou aprovada) por item.
- Só o cadastrante (ou a equipe) aprova ou recusa (RN-08).
- Reivindicação **aprovada** → item `entregue`. **Recusada** → item volta a `ativo`, a recusa fica no histórico e outra pessoa pode reivindicar.
- O **telefone** da outra parte só é liberado após a aprovação (RN-10).
- Coleta mínima de dados pessoais, alinhada à LGPD (RD-01). Telefone e matrícula são únicos.
- O e-mail é o login e é mantido em sincronia com o `username`.
- Senhas passam pelos validadores do Django (mínimo de 8 caracteres, não pode ser comum ou só numérica).
- Login, cadastro e chatbot têm limite de requisições por minuto.

## Documentação de engenharia

Todos os documentos estão na branch [`main`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main). Ordem sugerida de leitura:

| # | Documento | Para quê |
|---|---|---|
| 1 | [Histórias de usuário](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/historias-de-usuario.md) | O que cada usuário quer fazer |
| 2 | [Requisitos funcionais](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/requisitos-funcionais.md) | O que o sistema faz, com critérios de aceite |
| 3 | [Requisitos não funcionais](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/requisitos-nao-funcionais.md) | Como o sistema deve se comportar |
| 4 | [Regras de negócio, domínio e restrições](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/regras-negocio-dominio-restricoes.md) | Regras que o sistema precisa respeitar |
| 5 | [Modelagem](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/docs/modelos) | Casos de uso, domínio, sequência e estados |
| 6 | [Arquitetura](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/arquitetura.md) e [ADRs](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/docs/adr) | Como o sistema é organizado e por quê |
| 7 | [Plano de testes](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/plano-de-testes.md), [casos de teste](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/casos-de-teste.md) e [métricas](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/metricas.md) | Como a qualidade é verificada |
| 8 | [Rastreabilidade](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/rastreabilidade.md) | Liga requisito, modelagem, API, código e teste |

### Requisitos funcionais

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

### Requisitos não funcionais (ISO/IEC 25010)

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

### Modelagem

Os diagramas ficam em [`docs/modelos`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/docs/modelos) (PlantUML, com PNGs exportados) e o DER em [`docs/adr`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/docs/adr).

**Casos de uso**
![Casos de uso](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/modelos/img/01-casos-de-uso.png?raw=true)

**Modelo de domínio**
![Modelo de domínio](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/modelos/img/03-modelo-dominio.png?raw=true)

**Sequência: solicitar devolução**
![Sequência](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/modelos/img/04-sequencia-solicitar-devolucao.png?raw=true)

**Ciclo de vida do objeto**
![Estados do objeto](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/modelos/img/05-estados-objeto.png?raw=true)

A descrição do caso de uso mais crítico, o UC-04 (solicitar devolução), com fluxos principal, alternativos e de exceção, está em [`02-descricao-uc-solicitar-devolucao.md`](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/modelos/02-descricao-uc-solicitar-devolucao.md).

## Qualidade e testes

### Como executar

```bash
# backend: suíte completa (36 testes de unidade/integração + 31 dos casos documentados)
cd achados_campus/backend
python manage.py test

# somente os casos de teste documentados (CT-01 a CT-25 e CT-NF automatizáveis)
python manage.py test entidades.tests_casos -v 2

python scripts/verificar_ciclos.py        # CT-NF-07: dependências cíclicas
python scripts/testar_restauracao.py      # CT-NF-09: backup e restauração

# app (modelos, tratamento de erros, máscara de telefone)
cd achados_campus/mobile
flutter test
```

Nos testes de `tests_casos.py`, quando a implementação diverge da documentação, o teste afirma o comportamento **documentado** e é marcado como *falha esperada* (`expectedFailure`). A suíte continua verde (67 testes, 9 falhas esperadas) e a divergência fica provada em código.

### Resultado dos casos de teste

Execução de 30/11/2026 sobre o código da `master`. Detalhes em [`casos-de-teste.md`](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/casos-de-teste.md).

| Grupo | ✅ Aprovado | ⚠️ Ressalva / Parcial | ❌ Reprovado | ⏳ Não executado |
|---|---|---|---|---|
| Funcionais (25) | 13 | 7 | 5 | 0 |
| Não funcionais (9) | 1 | 2 | 1 | 5 |

- **Cobertura:** 94% nos módulos de regra de negócio, e nenhuma dependência cíclica (RNF-06 atendido).
- **Critério de saída do plano de testes não atingido:** dois casos *Must* estão reprovados: **CT-03** (foto obrigatória no cadastro de objeto encontrado) e **CT-22** (a lista de itens responde sem token).
- **Não executados:** carga com k6, monitoramento, varredura OWASP ZAP, usabilidade com participantes e execução em Android/iOS e contêiner.

### Evidências

| Onde | Conteúdo |
|---|---|
| [`teste/`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/teste) | Gravação de tela do app (29/11/2026) e log do servidor com a sessão real: cadastro, perfil, criação de itens, filtros e reivindicação |
| [`teste/evidencias/`](https://github.com/kronospe/ProjetoIntegrador1024/tree/main/teste/evidencias) | Saídas das execuções de 30/11/2026: casos de teste, latência indicativa, endpoints sem token, cobertura e ciclos, restauração do banco |

## Documentação × implementação

Os documentos usam a linguagem do domínio e uma stack **sugerida**; a implementação usa outros nomes em alguns pontos.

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
| RF-04 Solicitar devolução | Implementado | Exige prova de posse; o item passa a `reivindicado`. O código também permite reivindicar itens perdidos |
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
| Jest e Supertest | Testes do Django (`manage.py test`, 67 testes) |
| PostgreSQL (ADR-0002) | SQLite por padrão em desenvolvimento; PostgreSQL suportado |
| Fotos em object storage compatível com S3 | Pasta `media/` do servidor |
| Senhas com bcrypt | Hash padrão do Django (PBKDF2) |
| Respostas 422 de validação | Respostas 400 (padrão do DRF) |
| Serviço de push, `/saude`, backup e contêiner | Não implementados |

## Protocolos de rede utilizados

Ambiente de testes: **local**, com o cliente acessando o servidor de desenvolvimento do Django (`127.0.0.1:8000`, ou o IP do PC na rede local).

| Camada | Protocolos e tecnologias |
|---|---|
| Aplicação | HTTP (REST + JSON, multipart para fotos), JWT no cabeçalho `Authorization`, DNS (resolução de nomes, quando há domínio) |
| Transporte | TCP (porta 8000 no servidor de desenvolvimento) |
| Rede | IPv4 (loopback `127.0.0.1` nos testes locais; IP privado na rede Wi-Fi), NAT, ICMP |
| Enlace | Wi-Fi (IEEE 802.11), Ethernet (IEEE 802.3), ARP |
| Física | Ondas de rádio, par trançado, fibra óptica |

Nos testes em `localhost` o tráfego não sai do computador, então as camadas de enlace e física não são percorridas na prática. Como o sistema não foi publicado na internet, os testes usam HTTP sem criptografia; numa publicação real o tráfego usaria HTTPS (TLS, porta 443). O relatório técnico completo está em um documento à parte, entregue na disciplina de Redes de Computadores.

## Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| O app mostra "Não foi possível conectar ao servidor" | Backend desligado, URL errada (padrão `10.0.2.2`), firewall, ou celular em outra rede | Confira se o `runserver` está rodando e a URL usada (aparece na linha `[debug]` da mensagem) |
| `DisallowedHost` | O endereço usado não está em `ALLOWED_HOSTS` | Acrescente o IP ou o nome no `.env` e reinicie o servidor |
| Chrome: erro de CORS | `DEBUG=False` sem `CORS_ALLOWED_ORIGINS` | Use `DEBUG=True` ou defina a origem do app |
| Android: HTTP bloqueado | Falta `usesCleartextTraffic` | Veja os ajustes de plataforma acima |
| APK instalado não conecta | Falta a permissão `INTERNET`, ou o app aponta para `10.0.2.2` | Confira o `AndroidManifest.xml` e gere o APK com a URL do PC |
| `no such table` | Migrações não aplicadas | Rode `python manage.py migrate` |
| `flutter` não é reconhecido | Flutter fora do PATH | Adicione a pasta `flutter\bin` ao PATH e reinicie o terminal |

## Limitações conhecidas

- O servidor roda no computador do desenvolvedor: o app só funciona enquanto ele estiver ligado e acessível na rede.
- As fotos ficam em `backend/media/` e, no SQLite, o banco é um arquivo local; não há backup automático.
- O cadastro do **site** continua pedindo apenas nome, e-mail e senha; telefone, matrícula e curso são completados no perfil.
- O limite de requisições (throttling) usa cache local.
- Não há notificações push nem envio de e-mails (por exemplo, recuperação de senha).

## Segurança

- Nunca versione `.env`, senhas ou a `SECRET_KEY`.
- Em qualquer ambiente exposto à internet use `DEBUG=False`, HTTPS e uma `SECRET_KEY` exclusiva.

## Convenções

- **IDs:** `RF` (funcional), `RNF` (não funcional), `US` (história), `UC` (caso de uso), `RN` (regra de negócio), `RD` (requisito de domínio), `RS` (restrição), `CT` (caso de teste), `ADR` (decisão arquitetural).
- **Prioridade:** MoSCoW (*Must*, *Should*, *Could*, *Won't*).
- **‡** marca itens **derivados** dos diagramas e dos casos de uso, que precisam ser validados pelo grupo.
- **Diagramas:** C4 em Mermaid (renderizado pelo GitHub); UML e DER em PlantUML.

## Pendências

- Decidir, para cada divergência listada em [`casos-de-teste.md`](https://github.com/kronospe/ProjetoIntegrador1024/blob/main/docs/casos-de-teste.md), entre **corrigir o código** ou **atualizar a documentação**, e reexecutar os testes.
- Executar os casos não automatizados: carga com k6 (CT-NF-01 e CT-NF-03), monitoramento (CT-NF-02), varredura OWASP ZAP (CT-NF-05), usabilidade com participantes (CT-NF-06) e execução em Android/iOS e contêiner (CT-NF-08).
- Reexecutar os testes na máquina do grupo e substituir os arquivos de `teste/evidencias/` pelos próprios.
- Validar os itens marcados com ‡ (RF-06 a RF-10, RNF-06 a RNF-08, RN-05 a RN-10).
- Os documentos sugerem salvar evidências em `/testes/evidencias/`; elas estão em `teste/evidencias/`. Ajuste o plano de testes ou mova a pasta.
