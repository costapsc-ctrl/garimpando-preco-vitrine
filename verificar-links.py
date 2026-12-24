#!/usr/bin/env python3
"""
Verificação diária dos links da vitrine Garimpando Preço.

Lê site/produtos.json e testa cada link_afiliado ÚNICO uma vez só
(627 cards compartilham ~68 links; testar card a card estourava o
tempo e repetia a mesma requisição até 10x). O resultado é aplicado
a todos os cards que compartilham o link:
- link vivo  -> status_link="ok", ativo=True
- link morto -> status_link="morto", ativo=False (sai da vitrine, registro fica)
- card já marcado morto (confirmado no navegador) NUNCA é reativado por
  HTTP 200: a página-casca responde igual para anúncio removido. Esses
  cards ficam fora do teste e mantêm status_link="morto", ativo=False.
- dúvida (timeout, 403 anti-bot, 429) -> status_link="conferir", NÃO desativa
  (evita derrubar produto bom por bloqueio temporário da loja)

Limite conhecido (provado em 18/12/2026 com o Evo SL que caiu):
a Shopee responde HTTP 200 com a mesma página-casca para anúncio
vivo e para anúncio removido ("O produto não existe" só aparece
depois que o JavaScript roda no navegador). Por isso este script
detecta link quebrado, mas NÃO prova que o produto existe.
A prova de existência é a conferência rotativa no navegador real,
nas instruções do cron conferencia-diaria-links-garimpando:
a cada dia uma leva dos anúncios únicos é aberta no navegador,
cobrindo todos em cerca de uma semana.

Uso:
  python3 verificar-links.py --dry-run          # só relata, não grava
  python3 verificar-links.py                    # grava produtos.json + relatório
  python3 verificar-links.py --limite 50        # testa só os 50 primeiros links únicos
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
from collections import OrderedDict
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
PADRAO = BASE / "site" / "produtos.json"
UA = ("Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36")

# Sinais de produto removido nas páginas das lojas (texto em minúsculas).
# "o produto não existe" é a frase da Shopee quando o anúncio some;
# ela raramente vem no HTML cru (ver limite no topo), mas fica aqui
# para qualquer página que a entregue já renderizada.
MORTOS = [
    "o produto não existe", "o produto nao existe",
    "produto não existe", "produto nao existe",
    "produto não encontrado", "produto nao encontrado",
    "esta página não existe", "esta pagina nao existe",
    "anúncio finalizado", "anuncio finalizado",
    "publicação pausada", "publicacao pausada",
    "item not found", "page not found",
]

# A página-casca do link curto da Shopee traz o destino no CONFIG:
# httpUrl:"https://shopee.com.br/opaanlp/<shop_id>/<item_id>?..."
RE_DESTINO = re.compile(r"opaanlp(?:\\/|/)(\d+)(?:\\/|/)(\d+)")


def testar(url: str, timeout: float = 15.0) -> tuple[str, str]:
    """Retorna (status, detalhe): ok | morto | conferir."""
    req = urllib.request.Request(url, headers={"User-Agent": UA},
                                 method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
            corpo = r.read(262144).decode("utf-8", "ignore").lower()
            if any(s in corpo for s in MORTOS):
                return "morto", f"página de erro/removido ({final})"
            m = RE_DESTINO.search(corpo)
            destino = f" anúncio {m.group(1)}/{m.group(2)}" if m else ""
            return "ok", f"HTTP {r.status} -> {final}{destino}"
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
                    help="testar no máximo N links únicos (0 = todos)")
    ap.add_argument("--pausa", type=float, default=0.7,
                    help="segundos entre requisições")
    args = ap.parse_args()

    caminho = Path(args.arquivo)
    produtos = json.loads(caminho.read_text(encoding="utf-8"))
    # Morto confirmado (navegador) não volta por HTTP 200.
    mortos_ids = {id(p) for p in produtos
                  if p.get("status_link") == "morto"
                  and p.get("ativo") is False}
    com_link = [p for p in produtos
                if (p.get("link_afiliado") or "").strip()
                and id(p) not in mortos_ids]

    # Agrupa por link: um teste por anúncio, aplicado a todos os cards dele
    por_link: "OrderedDict[str, list]" = OrderedDict()
    for p in com_link:
        por_link.setdefault(p["link_afiliado"].strip(), []).append(p)
    links = list(por_link.items())
    if args.limite:
        links = links[:args.limite]

    print(f"{len(produtos)} produtos, {len(com_link)} cards com link, "
          f"{len(por_link)} links únicos para testar, "
          f"{len(mortos_ids)} cards mortos confirmados fora do teste"
          f"{' (dry-run)' if args.dry_run else ''}")
    if not links:
        print("Nenhum link_afiliado preenchido ainda — nada a verificar. "
              "Isso muda quando a Open API da Shopee sair.")
        return 0

    resultados = {"ok": [], "morto": [], "conferir": []}
    cards = {"ok": 0, "morto": 0, "conferir": 0}
    for i, (url, grupo) in enumerate(links, 1):
        status, detalhe = testar(url)
        resultados[status].append((grupo[0], detalhe, len(grupo)))
        cards[status] += len(grupo)
        print(f"[{i}/{len(links)}] {status:8} "
              f"{grupo[0].get('nome','')[:60]} "
              f"({len(grupo)} cards) — {detalhe}")
        if not args.dry_run:
            for p in grupo:
                p["status_link"] = status
                p["link_checado_em"] = date.today().isoformat()
                if status == "morto":
                    p["ativo"] = False
                elif status == "ok":
                    p["ativo"] = True
        if i < len(links):
            time.sleep(args.pausa)

    resumo = (f"links únicos: ok={len(resultados['ok'])} "
              f"morto={len(resultados['morto'])} "
              f"conferir={len(resultados['conferir'])} | "
              f"cards: ok={cards['ok']} morto={cards['morto']} "
              f"conferir={cards['conferir']}")
    print("Resumo:", resumo)
    print("Lembrete: HTTP 200 na Shopee não prova que o produto existe; "
          "a existência é conferida na rotação pelo navegador (cron diário).")

    if not args.dry_run:
        caminho.write_text(json.dumps(produtos, ensure_ascii=False),
                           encoding="utf-8")
        rel = BASE / f"relatorio-links-{date.today().isoformat()}.md"
        linhas = [f"# Verificação de links — {date.today().isoformat()}",
                  "", resumo, "",
                  "HTTP 200 na Shopee não prova existência do produto "
                  "(página-casca igual para anúncio removido); "
                  "existência é conferida na rotação pelo navegador.", ""]
        for status in ("morto", "conferir"):
            if resultados[status]:
                linhas.append(f"## {status} ({len(resultados[status])} links)")
                for p, d, n in resultados[status]:
                    linhas.append(f"- {p.get('nome')} ({p.get('loja')}, "
                                  f"{n} cards) — {d}")
                linhas.append("")
        rel.write_text("\n".join(linhas), encoding="utf-8")
        print(f"Gravado: {caminho} e {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
