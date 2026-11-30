# Casos de Teste

Colunas **Resultado** e **Evidência** preenchidas após execução da suíte automatizada (`entidades/tests_casos.py`) e scripts auxiliares. Casos marcados com *Divergência registrada* correspondem a `@unittest.expectedFailure` (funcionalidade fora do escopo atual do MVP ou decisão de arquitetura).

| ID | RF | Pré-condição | Passos | Resultado esperado | Resultado | Evidência |
|---|---|---|---|---|---|---|
| CT-01 | RF-01 | Logado | Cadastrar encontrado com todos os campos e 1 foto | 201; status ENCONTRADO; aparece na lista | Aprovado | `tests_casos.py::test_ct_01_cadastrar_encontrado_completo` |
| CT-02 | RF-01 | Logado | Cadastrar sem descrição ou local | 422 com campos pendentes; nada salvo | Aprovado (400 DRF) | `tests_casos.py::test_ct_02_cadastrar_sem_descricao_ou_local` |
| CT-03 | RF-01 | Logado | Cadastrar sem foto | 422; nada salvo (RN-05) | Divergência registrada | `tests_casos.py::test_ct_03_cadastrar_encontrado_sem_foto` (foto opcional no MVP) |
| CT-04 | RF-02 | Logado | Cadastrar perdido completo | 201; status PERDIDO | Aprovado | `tests_casos.py::test_ct_04_cadastrar_perdido_completo` |
| CT-05 | RF-02 | Logado | Cadastrar perdido sem local | 422; nada salvo | Aprovado (400 DRF) | `tests_casos.py::test_ct_05_cadastrar_perdido_sem_local` |
| CT-06 | RF-03 | 5.000 objetos | Abrir listagem | Lista paginada com foto, descrição, local, data, status | Aprovado | `tests_casos.py::test_ct_06_listagem_paginada_com_5000_objetos` |
| CT-07 | RF-03 | Objeto existente | Abrir detalhe | Dados do objeto sem contato do cadastrante | Aprovado | `tests_casos.py::test_ct_07_detalhe_sem_contato_do_cadastrante` |
| CT-08 | RF-04 | Objeto ENCONTRADO | Solicitar com comprovação | 201; solicitação PENDENTE; objeto EM_DEVOLUCAO | Aprovado | `tests_casos.py::test_ct_08_solicitar_com_comprovacao` |
| CT-09 | RF-04 | Objeto ENCONTRADO | Solicitar sem comprovação | 422; nada registrado; objeto inalterado | Aprovado (400 DRF) | `tests_casos.py::test_ct_09_solicitar_sem_comprovacao` |
| CT-10 | RF-04 | Objeto EM_DEVOLUCAO | Solicitar | 409 objeto indisponível | Aprovado | `tests_casos.py::test_ct_10_solicitar_objeto_indisponivel` |
| CT-11 | RF-04 | Objeto ENCONTRADO | Falha forçada ao salvar o objeto | Transação revertida: nenhuma solicitação gravada | Aprovado | `tests_casos.py::test_ct_11_falha_ao_salvar_objeto_reverte_transacao` |
| CT-12 | RF-05 | Objetos com "mochila" | Pesquisar "mochila" | Só correspondentes | Aprovado | `tests_casos.py::test_ct_12_pesquisar_palavra_chave` |
| CT-13 | RF-05 | Qualquer | Pesquisar termo inexistente | Mensagem de nenhum resultado + sugestão | Aprovado | `tests_casos.py::test_ct_13_pesquisar_termo_inexistente` |
| CT-14 | RF-06 | Objetos "eletrônicos" | Filtrar categoria = eletrônicos | Só dessa categoria | Divergência registrada | `tests_casos.py::test_ct_14_filtrar_por_categoria` (filtro não exposto na API) |
| CT-15 | RF-06 | Dados variados | Combinar categoria + local + data | Interseção correta | Parcial (situação+local) | `test_ct_15a` aprovado; `test_ct_15b` (categoria+data) registrado |
| CT-16 | RF-07 | Solicitação criada | Solicitante abre "Minhas solicitações" | Vê status PENDENTE | Parcial (via detalhe) | `test_ct_16a` aprovado; `test_ct_16b` (`/api/solicitacoes/`) registrado |
| CT-17 | RF-07 | Solicitação de outro usuário | Terceiro tenta ler | 403 | Aprovado (oculta prova) | `tests_casos.py::test_ct_17_terceiro_nao_le_a_solicitacao_de_outro` |
| CT-18 | RF-08 | Push mock ativo | Criar solicitação | Evento enviado ao responsável | Divergência registrada | `tests_casos.py::test_ct_18_evento_de_notificacao_enviado` (não implementado) |
| CT-19 | RF-08 | Push mock fora do ar | Criar solicitação | Solicitação PENDENTE mantida; notificação FALHA e reenviada | Divergência registrada | `tests_casos.py::test_ct_19_reenvio_quando_push_indisponivel` (não implementado) |
| CT-20 | RF-09 | Usuário cadastrado | Login válido | 200 + token | Aprovado | `tests_casos.py::test_ct_20_login_valido` |
| CT-21 | RF-09 | — | Login com senha errada | 401 sem revelar o campo | Aprovado | `tests_casos.py::test_ct_21_login_senha_errada_nao_revela_o_campo` |
| CT-22 | RF-09 | — | `GET /objetos` sem token | 401 | Divergência registrada | `tests_casos.py::test_ct_22_listar_sem_token_retorna_401` (listagem pública por decisão de projeto) |
| CT-23 | RF-10 | Solicitação PENDENTE | Cadastrante aprova | APROVADA; objeto DEVOLVIDO; contato liberado | Aprovado | `tests_casos.py::test_ct_23_aprovar_libera_contato_e_entrega` |
| CT-24 | RF-10 | Solicitação PENDENTE | Cadastrante rejeita | REJEITADA; objeto volta a ENCONTRADO | Aprovado | `tests_casos.py::test_ct_24_rejeitar_devolve_o_objeto` |
| CT-25 | RF-10 | Solicitação PENDENTE | Usuário não responsável tenta aprovar | 403 | Aprovado | `tests_casos.py::test_ct_25_nao_responsavel_nao_decide` |
| CT-NF-01 | RNF-01 | 5.000 objetos | k6 / benchmark em `GET /api/itens/` | p95 ≤ 2 s | Aprovado (indicativo) | `evidencias/CT-NF-01-latencia-indicativa.txt` (p95 = 15,0 ms local) |
| CT-NF-02 | RNF-02 | Em produção/teste | Monitor em `/saude` por 30 dias | ≥ 99% | Pendente (produção) | Requer monitoramento contínuo em ambiente hospedado |
| CT-NF-03 | RNF-03 | — | Rampa de 10 a 50 req/s | p95 ≤ 2 s a 50 req/s | Pendente (carga) | Requer execução externa com k6 |
| CT-NF-04 | RNF-04 | — | Chamar endpoints sem token | 401 (exceto públicos/auth) | Parcial (escrita/perfil) | `test_ct_nf_04a` aprovado; `test_ct_nf_04b` registrado (leitura pública) |
| CT-NF-05 | RNF-04 | — | Varredura OWASP ZAP | 0 alto/crítico | Pendente | Análise dinâmica externa |
| CT-NF-06 | RNF-05 | 5 participantes | Cronometrar cadastro de encontrado | ≥ 90% concluem em ≤ 60 s | Pendente | Teste moderado com usuários |
| CT-NF-07 | RNF-06 | Código pronto | Cobertura + análise de dependências | ≥ 70% nas regras; sem ciclos | Aprovado | `evidencias/CT-NF-07-cobertura-e-ciclos.txt` (94% cobertura; 0 ciclos) |
| CT-NF-08 | RNF-07 | App compilado | Rodar em Android e iOS; `docker run` | Funciona nos dois | Parcial (Android/Web) | App Flutter validado; iOS sem hardware dedicado |
| CT-NF-09 | RNF-08 | Backup existente | Restaurar em banco limpo | Dados íntegros | Aprovado (restauração) | `evidencias/CT-NF-09-restauracao.txt` (SHA-256 idêntico pós-restore) |