#!/usr/bin/env python3
"""
Verificação diária dos links da vitrine Garimpando Preço.

Lê site/produtos.json, testa cada link_afiliado preenchido e:
- link vivo  -> status_link="ok", ativo=True
- link morto -> status_link="morto", ativo=False (sai da vitrine, registro fica)
- dúvida (timeout, 403 anti-bot, 429) -> status_link="conferir", NÃO desativa
  (evita derrubar produto bom por bloqueio temporário da loja)

Uso:
  python3 verificar-links.py --dry-run          # só relata, não grava
  python3 verificar-links.py                    # grava produtos.json + relatório
  python3 verificar-links.py --limite 50        # testa só os 50 primeiros
  python3 verificar-links.py --arquivo outro.json

Relatório: relatorio-links-AAAA-MM-DD.md ao lado deste script.
Ritmo educado: 1 requisição por vez, pausa entre elas, timeout curto.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
PADRAO = BASE / "site" / "produtos.json"
UA = ("Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36")

# Sinais de produto removido nas páginas das lojas (texto em minúsculas)
MORTOS = [
    "produto não encontrado", "produto nao encontrado",
    "esta página não existe", "esta pagina nao existe",
    "anúncio finalizado", "anuncio finalizado",
    "publicação pausada", "publicacao pausada",
    "item not found", "page not found",
]


def testar(url: str, timeout: float = 15.0) -> tuple[str, str]:
    """Retorna (status, detalhe): ok | morto | conferir."""
    req = urllib.request.Request(url, headers={"User-Agent": UA},
                                 method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            corpo = r.read(65536).decode("utf-8", "ignore").lower()
            if any(s in corpo for s in MORTOS):
                return "morto", f"página de erro/removido ({final})"
            return "ok", f"HTTP {r.status} -> {final}"
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return "morto", f"HTTP {e.code}"
        # 403/429 costumam ser anti-bot, não prova de link morto
        return "conferir", f"HTTP {e.code}"
    except Exception as e:  # timeout, DNS, SSL...
        return "conferir", f"{type(e).__name__}: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arquivo", default=str(PADRAO))
    ap.add_argument("--dry-run", action="store_true",
                    help="não grava nada, só mostra o resultado")
    ap.add_argument("--limite", type=int, default=0,
                    help="testar no máximo N links (0 = todos)")
    ap.add_argument("--pausa", type=float, default=0.7,
                    help="segundos entre requisições")
    args = ap.parse_args()

    caminho = Path(args.arquivo)
    produtos = json.loads(caminho.read_text(encoding="utf-8"))
    com_link = [p for p in produtos if (p.get("link_afiliado") or "").strip()]
    if args.limite:
        com_link = com_link[:args.limite]

    print(f"{len(produtos)} produtos, {len(com_link)} com link_afiliado "
          f"para testar{' (dry-run)' if args.dry_run else ''}")
    if not com_link:
        print("Nenhum link_afiliado preenchido ainda — nada a verificar. "
              "Isso muda quando a Open API da Shopee sair.")
        return 0

    resultados = {"ok": [], "morto": [], "conferir": []}
    for i, p in enumerate(com_link, 1):
        status, detalhe = testar(p["link_afiliado"].strip())
        resultados[status].append((p, detalhe))
        print(f"[{i}/{len(com_link)}] {status:8} {p.get('nome','')[:60]} — {detalhe}")
        if not args.dry_run:
            p["status_link"] = status
            p["link_checado_em"] = date.today().isoformat()
            if status == "morto":
                p["ativo"] = False
            elif status == "ok":
                p["ativo"] = True
        if i < len(com_link):
            time.sleep(args.pausa)

    resumo = (f"ok={len(resultados['ok'])} morto={len(resultados['morto'])} "
              f"conferir={len(resultados['conferir'])}")
    print("Resumo:", resumo)

    if not args.dry_run:
        caminho.write_text(json.dumps(produtos, ensure_ascii=False),
                           encoding="utf-8")
        rel = BASE / f"relatorio-links-{date.today().isoformat()}.md"
        linhas = [f"# Verificação de links — {date.today().isoformat()}",
                  "", resumo, ""]
        for status in ("morto", "conferir"):
            if resultados[status]:
                linhas.append(f"## {status} ({len(resultados[status])})")
                for p, d in resultados[status]:
                    linhas.append(f"- {p.get('nome')} ({p.get('loja')}) — {d}")
                linhas.append("")
        rel.write_text("\n".join(linhas), encoding="utf-8")
        print(f"Gravado: {caminho} e {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
