"""CT-NF-09 — teste de backup e restauração do banco.

Cria um banco temporário com dados de exemplo, faz o backup lógico (dumpdata),
restaura em um banco limpo (migrate + loaddata) e compara os dados.

Uso (na pasta backend):  python scripts/testar_restauracao.py
Código de saída: 0 = dados íntegros, 1 = divergência.
Não altera o seu banco: usa arquivos SQLite temporários.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
PY = sys.executable

CONFIG = '''
import os
from config.settings import *  # noqa
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": os.environ["RESTORE_DB"]}}
'''

SEED = '''
import django
django.setup()
from django.contrib.auth.models import User
from entidades import services
from entidades.models import Aluno, Item
dono = User.objects.create_user('dono@x.com', 'dono@x.com', 'senha12345', first_name='Dono', last_name='Item')
outro = User.objects.create_user('outro@x.com', 'outro@x.com', 'senha12345', first_name='Outra', last_name='Pessoa')
Aluno.objects.create(usuario=dono, telefone='(81) 91111-1111', matricula=1, curso='Física')
Aluno.objects.create(usuario=outro, telefone='(81) 92222-2222', matricula=2, curso='Física')
for i in range(50):
    Item.objects.create(nome=f'Item {i}', descricao='d', local='biblioteca', situacao_Item='encontrado',
                        icone='fa-key', data_encontro='2026-10-01', cadastrado_por=dono)
a, b = Item.objects.get(nome='Item 0'), Item.objects.get(nome='Item 1')
services.criar_reivindicacao(a, outro, 'Tem meu nome na etiqueta interna')
services.decidir_reivindicacao(Item.objects.get(pk=a.pk), dono, 'aprovada')
services.criar_reivindicacao(b, outro, 'Chaveiro de gato azul no zíper')
services.decidir_reivindicacao(Item.objects.get(pk=b.pk), dono, 'recusada')
'''

RESUMO = '''
import django, json, hashlib
django.setup()
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from entidades.models import Aluno, Item, Reivindicacao
linhas = [(i.pk, i.nome, i.status_Item, i.cadastrado_por_id) for i in Item.objects.order_by('pk')]
linhas += [(r.pk, r.item_id, r.requerente_id, r.status_Reivindicacao, r.descricao_prova)
           for r in Reivindicacao.objects.order_by('pk')]
print(json.dumps({
    'usuarios': User.objects.count(), 'alunos': Aluno.objects.count(),
    'itens': Item.objects.count(), 'reivindicacoes': Reivindicacao.objects.count(),
    'itens_entregues': Item.objects.filter(status_Item='entregue').count(),
    'login_funciona_apos_restaurar': authenticate(username='dono@x.com', password='senha12345') is not None,
    'sha256_dos_dados': hashlib.sha256(json.dumps(linhas, default=str).encode()).hexdigest()[:16],
}, ensure_ascii=False, indent=2, sort_keys=True))
'''


def executar(args, banco, entrada=None):
    env = dict(os.environ, RESTORE_DB=str(banco), DJANGO_SETTINGS_MODULE='restore_settings',
               PYTHONPATH=os.pathsep.join([str(TMP), str(BACKEND)]), PYTHONIOENCODING='utf-8')
    r = subprocess.run([PY] + args, cwd=BACKEND, env=env, input=entrada,
                       capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        sys.exit(f'Falhou: {" ".join(args)}')
    return r.stdout.strip()


with tempfile.TemporaryDirectory() as pasta:
    TMP = Path(pasta)
    (TMP / 'restore_settings.py').write_text(CONFIG, encoding='utf-8')
    origem, destino, backup = TMP / 'origem.sqlite3', TMP / 'destino.sqlite3', TMP / 'backup.json'

    print('1) Banco de origem: migrate + dados de exemplo')
    executar(['manage.py', 'migrate', '-v0'], origem)
    executar(['-c', SEED], origem)
    antes = executar(['-c', RESUMO], origem)
    print(antes)

    print('\n2) Backup lógico (dumpdata)')
    executar(['manage.py', 'dumpdata', '--natural-foreign', '--natural-primary',
              '-e', 'contenttypes', '-e', 'auth.permission', '-e', 'sessions',
              '-e', 'admin.logentry', '--indent', '1', '-o', str(backup)], origem)
    print(f'   backup.json: {backup.stat().st_size} bytes')

    print('\n3) Restauração em banco limpo (migrate + loaddata)')
    executar(['manage.py', 'migrate', '-v0'], destino)
    print('  ', executar(['manage.py', 'loaddata', str(backup)], destino))
    depois = executar(['-c', RESUMO], destino)
    print(depois)

    print('\n4) Comparação')
    if json.loads(antes) == json.loads(depois):
        print('   IGUAIS: dados íntegros após a restauração.')
        sys.exit(0)
    print('   DIVERGENTES: a restauração não reproduziu os dados.')
    sys.exit(1)
