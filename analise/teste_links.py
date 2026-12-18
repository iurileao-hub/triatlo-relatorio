"""Teste do teste de links (SSRF) do artefato de julgamento: chama a função que o script USA (`testar_links`),
não a auxiliar. Motivo (12/12): de 01/12 a 12/12 uma 2ª `testar_links` sem filtro, mais abaixo no arquivo,
anulava a versão segura; o teste da época chamou a auxiliar e passou.

Uso: python3 analise/teste_links.py [caminho/do/artefato_iuri.py]
"""
import ast
import importlib.util
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

alvo = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("artefato_iuri.py"))

# 1) causa raiz: nenhuma função de topo definida duas vezes
defs = Counter(n.name for n in ast.parse(alvo.read_text()).body if isinstance(n, ast.FunctionDef))
dup = [f for f, n in defs.items() if n > 1]
assert not dup, f"FALHOU: função definida mais de uma vez: {dup}"

# 2) comportamento da função usada
sys.path.insert(0, str(Path(__file__).parent))
spec = importlib.util.spec_from_file_location("alvo_artefato", alvo)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
A.LINKS = Path(tempfile.mkdtemp()) / "links.json"
casos = ["https://127.0.0.1/", "https://169.254.169.254/latest/meta-data/", "https://localhost/",
         "https://10.0.0.1/x", "http://example.com/"]
r = A.testar_links(set(casos))
ruins = {u: v for u, v in r.items() if v not in ("host_recusado", "nao_https")}
assert not ruins, f"FALHOU: links internos/não https não recusados: {json.dumps(ruins)}"
print(f"PASSOU: sem funções duplicadas; testar_links recusa os {len(casos)} casos")
