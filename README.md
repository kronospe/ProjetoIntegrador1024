# CampusAchados

Sistema de **achados e perdidos para campus universitário**. Alunos cadastram itens perdidos ou encontrados, buscam por nome, local e situação, e **reivindicam** a devolução de um item enviando uma prova de que ele é seu. Quem cadastrou o item analisa a prova e aprova ou recusa.

O projeto tem duas partes que compartilham as mesmas regras de negócio:

| Parte | Tecnologia | Pasta |
|---|---|---|
| **API REST** e **site web** | Django 6, Django REST Framework, JWT | `achados_campus/backend` |
| **Aplicativo móvel** | Flutter (Dart) | `achados_campus/mobile` |

> **Projeto Integrador** — Turma **ADSM04A**
> Integrantes: Arthur Henrique Souza Barros e Guilherme Pereira dos Santos.
> Disciplinas integradas: Programação para Dispositivos Móveis, Redes de Computadores (Cloud Computing) e Engenharia e Qualidade de Software.

---

## Sumário
1. [Funcionalidades](#funcionalidades)
2. [Arquitetura](#arquitetura)
3. [Estrutura do repositório](#estrutura-do-repositório)
4. [Pré-requisitos](#pré-requisitos)
5. [Rodando o backend](#rodando-o-backend)
6. [Rodando o app Flutter](#rodando-o-app-flutter)
7. [Variáveis de ambiente](#variáveis-de-ambiente)
8. [API](#api)
9. [Regras de negócio](#regras-de-negócio)
10. [Testes](#testes)
11. [Protocolos de rede utilizados](#protocolos-de-rede-utilizados)
12. [Solução de problemas](#solução-de-problemas)
13. [Limitações conhecidas](#limitações-conhecidas)

---

## Funcionalidades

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

- O app e o site usam as mesmas regras, concentradas em `entidades/services.py`.
- A autenticação do app usa **JWT** (token de acesso de 1 hora, renovado automaticamente com o token de refresh de 30 dias).
- As fotos são validadas, giradas conforme o EXIF, limitadas a 1280 px e convertidas para JPEG no servidor.

**Principais bibliotecas**

| Camada | Bibliotecas |
|---|---|
| Backend | Django 6.0, Django REST Framework, Simple JWT, django-cors-headers, Pillow, RapidFuzz, psycopg2 |
| App | flutter_riverpod, go_router, dio, flutter_secure_storage, image_picker, url_launcher, material_ui |

## Estrutura do repositório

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
│   │   └── tests.py            # 36 testes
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

- Por padrão, a lista mostra só itens **ativos**. O dono vê todos os seus itens em `meus=1`.
- O **status** do item (`ativo`, `reivindicado`, `entregue`) só muda por meio de reivindicações; o cliente não consegue defini-lo.
- Ninguém reivindica o próprio item. Só pode existir **uma reivindicação ativa** (pendente ou aprovada) por item.
- Reivindicação **aprovada** → item `entregue`. **Recusada** → item volta a `ativo`, a recusa fica no histórico e outra pessoa pode reivindicar.
- A **prova** só aparece para o dono, o requerente e a equipe. O **telefone** da outra parte só é liberado após a aprovação.
- Telefone e matrícula são únicos. O e-mail é o login e é mantido em sincronia com o `username`.
- Senhas passam pelos validadores do Django (mínimo de 8 caracteres, não pode ser comum ou só numérica).
- Login, cadastro e chatbot têm limite de requisições por minuto.

## Testes

```bash
# backend (36 testes: API, site, imagens, throttling, reivindicações)
cd achados_campus/backend
python manage.py test

# app (modelos, tratamento de erros, máscara de telefone)
cd achados_campus/mobile
flutter test
```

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
