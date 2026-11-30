"""CT-NF-07 — verifica dependências cíclicas entre os módulos do app `entidades`.

Uso (na pasta backend):  python scripts/verificar_ciclos.py
Código de saída: 0 = sem ciclos, 1 = há ciclos.
"""
import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PACOTE = RAIZ / 'entidades'


def nome_modulo(caminho: Path) -> str:
    partes = caminho.relative_to(RAIZ).with_suffix('').parts
    if partes[-1] == '__init__':
        partes = partes[:-1]
    return '.'.join(partes)


def resolver(origem: str, alvo: str, nivel: int, eh_pacote: bool) -> str:
    if nivel == 0:
        return alvo
    base = origem.split('.')
    if not eh_pacote:
        base = base[:-1]
    base = base[: len(base) - (nivel - 1)]
    return '.'.join(base + ([alvo] if alvo else []))


def main() -> int:
    arquivos = [p for p in PACOTE.rglob('*.py')
                if 'migrations' not in p.parts and p.name not in ('tests.py', 'tests_casos.py')]
    modulos = {nome_modulo(p): p for p in arquivos}
    grafo = {m: set() for m in modulos}

    for modulo, caminho in modulos.items():
        arvore = ast.parse(caminho.read_text(encoding='utf-8'))
        eh_pacote = caminho.name == '__init__.py'
        for no in ast.walk(arvore):  # inclui imports feitos dentro de funções
            if isinstance(no, ast.ImportFrom):
                destino = resolver(modulo, no.module or '', no.level, eh_pacote)
                candidatos = [destino] + [f'{destino}.{a.name}' for a in no.names]
            elif isinstance(no, ast.Import):
                candidatos = [a.name for a in no.names]
            else:
                continue
            for c in candidatos:
                if c in modulos and c != modulo:
                    grafo[modulo].add(c)

    ciclos, visitando, visitado = [], [], set()

    def dfs(m):
        visitando.append(m)
        for v in sorted(grafo[m]):
            if v in visitando:
                ciclos.append(visitando[visitando.index(v):] + [v])
            elif v not in visitado:
                dfs(v)
        visitando.pop()
        visitado.add(m)

    for m in sorted(grafo):
        if m not in visitado:
            dfs(m)

    print(f'{len(modulos)} módulos analisados, {sum(len(v) for v in grafo.values())} dependências.')
    for m in sorted(grafo):
        if grafo[m]:
            print(f'  {m} -> {", ".join(sorted(grafo[m]))}')
    if ciclos:
        print('\nCICLOS ENCONTRADOS:')
        for c in ciclos:
            print('  ' + ' -> '.join(c))
        return 1
    print('\nNenhuma dependência cíclica encontrada.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
