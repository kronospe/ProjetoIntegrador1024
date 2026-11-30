"""Casos de teste documentados (docs/casos-de-teste.md) executados contra o código.

Cada método `test_ct_XX_...` corresponde ao caso de teste CT-XX.

Convenção:
  * O teste afirma o comportamento DOCUMENTADO (resultado esperado do caso).
  * Quando a implementação diverge da documentação, o teste fica marcado com
    `@unittest.expectedFailure`: a suíte continua verde, mas a divergência fica
    registrada e provada em código. Se a funcionalidade for implementada, o
    teste passa a "unexpected success" e a marcação deve ser removida.

Como executar:
    python manage.py test entidades.tests_casos -v 2
"""
import json
import tempfile
import time
import unittest
from datetime import date
from unittest import mock

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase as _APITestCase

from . import services
from .models import Aluno, Item, Reivindicacao
from .tests import foto_fake, item_payload, novo_usuario

MEDIA_CASOS = tempfile.mkdtemp()

STATUS_REJEICAO = (400, 422)  # a API (DRF) responde 400; a documentação cita 422


class APITestCase(_APITestCase):
    def _pre_setup(self):
        super()._pre_setup()
        cache.clear()  # o throttling não deve vazar entre os casos


@override_settings(MEDIA_ROOT=MEDIA_CASOS)
class CasosDeTeste(APITestCase):
    def setUp(self):
        self.dono = novo_usuario('dono@x.com', nome='Dono Item')
        self.outro = novo_usuario('outro@x.com', nome='Outra Pessoa')
        self.terceiro = novo_usuario('terceiro@x.com', nome='Terceiro Aluno')
        Aluno.objects.create(usuario=self.dono, telefone='(81) 91111-1111',
                             matricula=1, curso='Física')
        Aluno.objects.create(usuario=self.outro, telefone='(81) 92222-2222',
                             matricula=2, curso='Física')

    # -- auxiliares ---------------------------------------------------------
    def logar(self, user):
        self.client.force_authenticate(user)

    def criar_item(self, user=None, **kw):
        self.logar(user or self.dono)
        r = self.client.post('/api/itens/', item_payload(**kw), format='multipart')
        self.assertEqual(r.status_code, 201, r.data)
        return r.data

    def reivindicar(self, item_id, user=None, prova='Tem meu nome na etiqueta interna'):
        self.logar(user or self.outro)
        return self.client.post(f'/api/itens/{item_id}/reivindicar/',
                                {'descricao_prova': prova}, format='json')

    def decidir(self, item_id, decisao, user=None):
        self.logar(user or self.dono)
        return self.client.post(f'/api/itens/{item_id}/decidir/',
                                {'decisao': decisao}, format='json')

    # ======================================================================
    # RF-01 — Cadastrar objeto encontrado
    # ======================================================================
    def test_ct_01_cadastrar_encontrado_completo(self):
        self.logar(self.dono)
        r = self.client.post('/api/itens/', item_payload(foto=foto_fake()), format='multipart')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['situacao_item'], 'encontrado')
        self.assertIsNotNone(r.data['foto'])
        ids = [i['id'] for i in self.client.get('/api/itens/').data['results']]
        self.assertIn(r.data['id'], ids)  # aparece na lista de consulta

    def test_ct_02_cadastrar_sem_descricao_ou_local(self):
        self.logar(self.dono)
        for campo in ('descricao', 'local'):
            dados = item_payload(foto=foto_fake())
            dados.pop(campo)
            r = self.client.post('/api/itens/', dados, format='multipart')
            self.assertIn(r.status_code, STATUS_REJEICAO, campo)
            self.assertIn(campo, r.data)  # indica o campo pendente
        self.assertEqual(Item.objects.count(), 0)  # nada salvo

    @unittest.expectedFailure  # RN-05 não implementada: a foto é opcional
    def test_ct_03_cadastrar_encontrado_sem_foto(self):
        self.logar(self.dono)
        r = self.client.post('/api/itens/', item_payload(), format='multipart')
        self.assertIn(r.status_code, STATUS_REJEICAO)
        self.assertEqual(Item.objects.count(), 0)

    # ======================================================================
    # RF-02 — Cadastrar objeto perdido
    # ======================================================================
    def test_ct_04_cadastrar_perdido_completo(self):
        r = self.criar_item(situacao_item='perdido', nome='Fone de ouvido')
        self.assertEqual(r['situacao_item'], 'perdido')
        self.assertEqual(r['status_item'], 'ativo')

    def test_ct_05_cadastrar_perdido_sem_local(self):
        self.logar(self.dono)
        dados = item_payload(situacao_item='perdido')
        dados.pop('local')
        r = self.client.post('/api/itens/', dados, format='multipart')
        self.assertIn(r.status_code, STATUS_REJEICAO)
        self.assertIn('local', r.data)
        self.assertEqual(Item.objects.count(), 0)

    # ======================================================================
    # RF-03 — Consultar objetos
    # ======================================================================
    def test_ct_06_listagem_paginada_com_5000_objetos(self):
        Item.objects.bulk_create([
            Item(nome=f'Item {i}', descricao='Descrição', local='biblioteca',
                 situacao_Item='encontrado', icone='fa-laptop',
                 data_encontro=date(2026, 10, 1), cadastrado_por=self.dono)
            for i in range(5000)])
        self.logar(self.outro)
        r = self.client.get('/api/itens/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 5000)
        self.assertEqual(len(r.data['results']), 20)  # paginada
        self.assertIsNotNone(r.data['next'])
        for campo in ('foto', 'nome', 'descricao', 'local_display',
                      'data_encontro', 'status_item'):
            self.assertIn(campo, r.data['results'][0])

    def test_ct_07_detalhe_sem_contato_do_cadastrante(self):
        item = self.criar_item()
        for user in (self.outro, None):  # logado e visitante
            self.client.force_authenticate(user)
            r = self.client.get(f"/api/itens/{item['id']}/")
            self.assertEqual(r.status_code, 200)
            texto = json.dumps(r.data)
            self.assertNotIn('telefone', texto)
            self.assertNotIn('91111-1111', texto)
            self.assertNotIn('dono@x.com', texto)

    # ======================================================================
    # RF-04 — Solicitar devolução (reivindicar)
    # ======================================================================
    def test_ct_08_solicitar_com_comprovacao(self):
        item = self.criar_item()
        r = self.reivindicar(item['id'])
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['status'], 'pendente')
        self.assertEqual(Item.objects.get(pk=item['id']).status_Item, 'reivindicado')

    def test_ct_09_solicitar_sem_comprovacao(self):
        item = self.criar_item()
        r = self.reivindicar(item['id'], prova='')
        self.assertIn(r.status_code, STATUS_REJEICAO)
        self.assertIn('descricao_prova', r.data)
        self.assertEqual(Reivindicacao.objects.count(), 0)
        self.assertEqual(Item.objects.get(pk=item['id']).status_Item, 'ativo')

    def test_ct_10_solicitar_objeto_indisponivel(self):
        item = self.criar_item()
        self.assertEqual(self.reivindicar(item['id']).status_code, 201)
        r = self.reivindicar(item['id'], user=self.terceiro)
        self.assertEqual(r.status_code, 409)

    def test_ct_11_falha_ao_salvar_objeto_reverte_transacao(self):
        item = Item.objects.get(pk=self.criar_item()['id'])
        with mock.patch.object(Item, 'save', side_effect=RuntimeError('falha forçada')):
            with self.assertRaises(RuntimeError):
                services.criar_reivindicacao(item, self.outro, 'Tem meu nome na etiqueta')
        self.assertEqual(Reivindicacao.objects.count(), 0)  # nada gravado
        item.refresh_from_db()
        self.assertEqual(item.status_Item, 'ativo')

    # ======================================================================
    # RF-05 / RF-06 — Pesquisar e filtrar
    # ======================================================================
    def test_ct_12_pesquisar_palavra_chave(self):
        for nome in ('Mochila azul', 'Mochila preta', 'Caderno'):
            self.criar_item(nome=nome)
        r = self.client.get('/api/itens/?q=mochila')
        self.assertEqual(r.data['count'], 2)
        self.assertTrue(all('mochila' in i['nome'].lower() for i in r.data['results']))

    def test_ct_13_pesquisar_termo_inexistente(self):
        self.criar_item(nome='Mochila azul')
        r = self.client.get('/api/itens/?q=zzzz')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 0)
        self.assertEqual(r.data['results'], [])  # o app exibe "Nenhum item encontrado"

    @unittest.expectedFailure  # não existe filtro por categoria na API
    def test_ct_14_filtrar_por_categoria(self):
        self.criar_item(nome='Notebook', icone='fa-laptop')
        self.criar_item(nome='Chave', icone='fa-key')
        r = self.client.get('/api/itens/?categoria=fa-laptop')
        self.assertEqual([i['nome'] for i in r.data['results']], ['Notebook'])

    def test_ct_15a_combinar_situacao_e_local(self):
        self.criar_item(nome='A', situacao_item='encontrado', local='sala_aula')
        self.criar_item(nome='B', situacao_item='encontrado', local='laboratorio')
        self.criar_item(nome='C', situacao_item='perdido', local='sala_aula')
        r = self.client.get('/api/itens/?situacao=encontrado&local=sala_aula')
        self.assertEqual([i['nome'] for i in r.data['results']], ['A'])  # interseção

    @unittest.expectedFailure  # filtros por categoria e por data não implementados
    def test_ct_15b_combinar_categoria_e_data(self):
        self.criar_item(nome='A', icone='fa-laptop', data_encontro='2026-10-01')
        self.criar_item(nome='B', icone='fa-laptop', data_encontro='2026-10-05')
        self.criar_item(nome='C', icone='fa-key', data_encontro='2026-10-05')
        r = self.client.get('/api/itens/?categoria=fa-laptop&data=2026-10-05')
        self.assertEqual([i['nome'] for i in r.data['results']], ['B'])

    # ======================================================================
    # RF-07 — Acompanhar status das solicitações
    # ======================================================================
    def test_ct_16a_solicitante_ve_status_pendente(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        self.logar(self.outro)
        r = self.client.get(f"/api/itens/{item['id']}/")
        self.assertEqual(r.data['reivindicacao']['status'], 'pendente')

    @unittest.expectedFailure  # não existe a lista "Minhas solicitações"
    def test_ct_16b_lista_minhas_solicitacoes(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        self.logar(self.outro)
        r = self.client.get('/api/solicitacoes/')
        self.assertEqual(r.status_code, 200)

    def test_ct_17_terceiro_nao_le_a_solicitacao_de_outro(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        self.logar(self.terceiro)
        r = self.client.get(f"/api/itens/{item['id']}/")
        # a API responde 200 (item público), mas a solicitação vem sem a prova
        self.assertEqual(r.data['reivindicacao'], {'status': 'pendente'})
        self.assertNotIn('descricao_prova', json.dumps(r.data))
        self.assertNotIn('requerente', json.dumps(r.data))

    # ======================================================================
    # RF-08 — Notificar o responsável (não implementado)
    # ======================================================================
    @unittest.expectedFailure
    def test_ct_18_evento_de_notificacao_enviado(self):
        import importlib
        importlib.import_module('entidades.notificacoes')

    @unittest.expectedFailure
    def test_ct_19_reenvio_quando_push_indisponivel(self):
        import importlib
        importlib.import_module('entidades.notificacoes')

    # ======================================================================
    # RF-09 — Autenticar usuário
    # ======================================================================
    def test_ct_20_login_valido(self):
        r = self.client.post('/api/auth/login/',
                             {'email': 'dono@x.com', 'senha': 'senha12345'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data['access'])

    def test_ct_21_login_senha_errada_nao_revela_o_campo(self):
        errada = self.client.post('/api/auth/login/',
                                  {'email': 'dono@x.com', 'senha': 'errada'}, format='json')
        inexistente = self.client.post('/api/auth/login/',
                                       {'email': 'naoexiste@x.com', 'senha': 'errada'},
                                       format='json')
        self.assertEqual(errada.status_code, 401)
        self.assertEqual(inexistente.status_code, 401)
        self.assertEqual(errada.data, inexistente.data)  # mesma resposta nos dois casos

    @unittest.expectedFailure  # a lista de itens é pública por decisão de projeto
    def test_ct_22_listar_sem_token_retorna_401(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/api/itens/').status_code, 401)

    # ======================================================================
    # RF-10 — Analisar solicitação
    # ======================================================================
    def test_ct_23_aprovar_libera_contato_e_entrega(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        r = self.decidir(item['id'], 'aprovada')
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data['reivindicacao']['status'], 'aprovada')
        self.assertEqual(r.data['status_item'], 'entregue')
        self.assertEqual(r.data['reivindicacao']['contato'], '(81) 92222-2222')
        self.logar(self.outro)  # o solicitante recebe o contato do cadastrante
        det = self.client.get(f"/api/itens/{item['id']}/").data
        self.assertEqual(det['reivindicacao']['contato'], '(81) 91111-1111')

    def test_ct_24_rejeitar_devolve_o_objeto(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        r = self.decidir(item['id'], 'recusada')
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(Reivindicacao.objects.get().status_Reivindicacao, 'recusada')
        self.assertEqual(r.data['status_item'], 'ativo')

    def test_ct_25_nao_responsavel_nao_decide(self):
        item = self.criar_item()
        self.reivindicar(item['id'])
        for user in (self.outro, self.terceiro):  # requerente e terceiro
            self.assertEqual(self.decidir(item['id'], 'aprovada', user=user).status_code, 403)
        self.assertEqual(Reivindicacao.objects.get().status_Reivindicacao, 'pendente')

    # ======================================================================
    # Não funcionais automatizáveis
    # ======================================================================
    def _endpoints_sem_token(self):
        """Todos os endpoints, exceto login, cadastro e refresh (CT-NF-04)."""
        item = self.criar_item()['id']
        self.client.force_authenticate(None)
        return [
            ('GET', '/api/itens/'),
            ('POST', '/api/itens/'),
            ('GET', f'/api/itens/{item}/'),
            ('PATCH', f'/api/itens/{item}/'),
            ('DELETE', f'/api/itens/{item}/'),
            ('POST', f'/api/itens/{item}/reivindicar/'),
            ('POST', f'/api/itens/{item}/decidir/'),
            ('GET', '/api/perfil/'),
            ('PUT', '/api/perfil/'),
            ('GET', '/api/opcoes/'),
            ('POST', '/api/chatbot/'),
        ]

    def _status_sem_token(self):
        resultado = {}
        for metodo, url in self._endpoints_sem_token():
            r = getattr(self.client, metodo.lower())(url, {}, format='json')
            resultado[f'{metodo} {url}'] = r.status_code
        return resultado

    def test_ct_nf_04a_endpoints_de_escrita_e_perfil_exigem_token(self):
        res = self._status_sem_token()
        for chave, codigo in res.items():
            metodo = chave.split()[0]
            if metodo in ('POST', 'PUT', 'PATCH', 'DELETE') and 'chatbot' not in chave:
                self.assertEqual(codigo, 401, chave)
        self.assertEqual(res['GET /api/perfil/'], 401)

    @unittest.expectedFailure  # itens (lista/detalhe), opções e chatbot são públicos
    def test_ct_nf_04b_100_por_cento_dos_endpoints_exigem_token(self):
        res = self._status_sem_token()
        protegidos = sum(1 for c in res.values() if c == 401)
        print(f'\n[CT-NF-04] {protegidos} de {len(res)} endpoints exigem token; '
              f'públicos: {[k for k, c in res.items() if c != 401]}')
        self.assertEqual(protegidos, len(res))

    def test_ct_nf_01_indicativo_latencia_listagem_5000_objetos(self):
        """Medição INDICATIVA local (cliente de teste, sem rede nem k6).

        Não substitui o teste de carga do CT-NF-01 (k6, 4G)."""
        Item.objects.bulk_create([
            Item(nome=f'Mochila {i}' if i % 10 == 0 else f'Item {i}', descricao='Descrição',
                 local='biblioteca', situacao_Item='encontrado', icone='fa-laptop',
                 data_encontro=date(2026, 10, 1), cadastrado_por=self.dono)
            for i in range(5000)])
        self.logar(self.outro)
        tempos = []
        for i in range(100):
            url = '/api/itens/?page=1' if i % 2 == 0 else '/api/itens/?q=mochila&page=1'
            t0 = time.perf_counter()
            r = self.client.get(url)
            tempos.append(time.perf_counter() - t0)
            self.assertEqual(r.status_code, 200)
        tempos.sort()
        p95 = tempos[int(len(tempos) * 0.95) - 1]
        print(f'\n[CT-NF-01 indicativo] 100 requisições, 5.000 objetos: '
              f'mediana={tempos[50] * 1000:.1f} ms  p95={p95 * 1000:.1f} ms  '
              f'máx={tempos[-1] * 1000:.1f} ms')
        self.assertLessEqual(p95, 2.0)
