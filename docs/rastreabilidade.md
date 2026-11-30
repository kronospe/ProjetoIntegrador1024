# Matriz de Rastreabilidade

Liga requisito → história → modelagem → implementação → teste. A coluna **Código** mapeia os arquivos reais do backend Django (`achados_campus/backend/entidades/`) e do aplicativo Flutter (`achados_campus/mobile/lib/`).

| RF | US | Caso de uso / diagrama | Entidades (modelo/DER) | Endpoint API | Módulo | Código real | Casos de teste |
|---|---|---|---|---|---|---|---|
| RF-01 | US-01 | 01-casos-de-uso; 05-estados | Item (`objeto`), Foto, Categoria, Local | `POST /api/itens/` | Objetos | `entidades/api/views.py`, `serializers.py`, `services.py` | CT-01 a CT-03 |
| RF-02 | US-05 | 01-casos-de-uso; 05-estados | Item (`objeto`), Categoria, Local | `POST /api/itens/` | Objetos | `entidades/api/views.py`, `serializers.py`, `models.py` | CT-04, CT-05 |
| RF-03 | US-02 | 01-casos-de-uso | Item (`objeto`), Foto | `GET /api/itens/`, `GET /api/itens/{id}/` | Objetos | `entidades/api/views.py`, `serializers.py` | CT-06, CT-07 |
| RF-04 | US-04 | UC-04; 04-sequência; 05-estados | Reivindicacao (`solicitacao_devolucao`), Item | `POST /api/itens/{id}/reivindicar/` | Devoluções | `entidades/services.py` (`criar_reivindicacao`), `api/views.py` | CT-08 a CT-11 |
| RF-05 | US-03 | 01-casos-de-uso | Item (`objeto`) | `GET /api/itens/?q=` | Busca | `entidades/api/views.py` | CT-12, CT-13 |
| RF-06 | US-03 | 01-casos-de-uso | Item (`objeto`), Local | `GET /api/itens/?situacao=&local=` | Busca | `entidades/api/views.py` | CT-14, CT-15 |
| RF-07 | US-04 | UC-04; 05-estados | Reivindicacao (`solicitacao_devolucao`) | `GET /api/itens/{id}/` | Devoluções | `entidades/api/serializers.py` | CT-16, CT-17 |
| RF-08 | US-08 | UC-04 (E2); 04-sequência | Notificacao (planejada) | evento interno → push | Notificações | _não implementado no MVP (registrado em `tests_casos.py`)_ | CT-18, CT-19 |
| RF-09 | US-06 | 01-casos-de-uso | User, Aluno (`usuario`) | `POST /api/auth/login/`, `/cadastro/` | Autenticação | `entidades/api/views.py`, `serializers.py`, `signals.py` | CT-20 a CT-22 |
| RF-10 | US-07 | 01-casos-de-uso; 05-estados | Reivindicacao, Item | `POST /api/itens/{id}/decidir/` | Devoluções | `entidades/services.py`, `api/views.py`, `serializers.py` | CT-23 a CT-25 |

| RNF | Decisão arquitetural | Verificação (teste) |
|---|---|---|
| RNF-01 | ADR-0001, ADR-0002 (paginação e consultas otimizadas) | CT-NF-01 (`evidencias/CT-NF-01-latencia-indicativa.txt`) |
| RNF-02 | ADR-0001 (stateless, várias instâncias) | CT-NF-02 |
| RNF-03 | ADR-0001 (escala horizontal) | CT-NF-03 |
| RNF-04 | Autenticação JWT central; RN-10 | CT-NF-04, CT-NF-05 |
| RNF-05 | API sob medida para o app Flutter | CT-NF-06 |
| RNF-06 | Monólito modular sem ciclos de importação | CT-NF-07 (`evidencias/CT-NF-07-cobertura-e-ciclos.txt`) |
| RNF-07 | Flutter (Dart); backend empacotável | CT-NF-08 |
| RNF-08 | Backup lógico (`dumpdata` / `loaddata`) | CT-NF-09 (`evidencias/CT-NF-09-restauracao.txt`) |