#!/usr/bin/env python3
"""Sinais públicos de dor para a estratégia dores-da-audiencia. Sem chave e sem login.

Procura, dentro da janela, conversas em que gestores e donos descrevem travamentos
com IA na empresa. Cada fonte que falha vira uma lacuna. As outras continuam.
Saída: um JSON na saída padrão. Não guarda nome de usuário.

Uso:
  python3 .agents/skills/content-swarm/scripts/sinais_de_dor.py --horas 24
"""

from __future__ import annotations

import argparse
import html
import json
import re
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)

# Frases de quem compra ou é cobrado a adotar IA, não de quem constrói modelo.
CONSULTAS_COMENTARIOS_HN = (
    "management wants AI",
    "leadership AI mandate",
    "CEO wants AI",
    "my boss AI",
    "AI strategy company",
    "AI pilot",
    "AI ROI",
    "where to start with AI",
    "AI consultants",
    "employees using ChatGPT",
)

# Fios mensais de vaga trazem currículo, não dor de empresa.
FIOS_IGNORADOS = re.compile(r"who is hiring|who wants to be hired|seeking freelancer", re.IGNORECASE)

SUBS_REDDIT = ("smallbusiness", "Entrepreneur", "ITManagers", "consulting", "msp")


def buscar(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Accept": "*/*", "Accept-Language": "pt-BR,en;q=0.8"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(800_000)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def limpar(texto: str, limite: int = 320) -> str:
    texto = re.sub(r"<[^>]+>", " ", html.unescape(texto or ""))
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto[:limite] + ("..." if len(texto) > limite else "")


def hn_comentarios(inicio: datetime) -> dict:
    ts = int(inicio.timestamp())
    por_fio: dict[str, dict] = {}
    contagem: dict[str, set] = defaultdict(set)
    for consulta in CONSULTAS_COMENTARIOS_HN:
        filtro = urllib.parse.quote(f"created_at_i>{ts}")
        url = (
            "https://hn.algolia.com/api/v1/search?"
            f"query={urllib.parse.quote(consulta)}&tags=comment"
            f"&numericFilters={filtro}&hitsPerPage=20"
        )
        bruto = json.loads(buscar(url))
        for hit in bruto.get("hits") or []:
            fio = str(hit.get("story_id") or "")
            oid = str(hit.get("objectID") or "")
            if not fio or not oid or FIOS_IGNORADOS.search(hit.get("story_title") or ""):
                continue
            contagem[fio].add(oid)
            item = por_fio.setdefault(
                fio,
                {
                    "fio": hit.get("story_title") or "",
                    "url_fio": f"https://news.ycombinator.com/item?id={fio}",
                    "trechos": [],
                    "consultas": set(),
                },
            )
            item["consultas"].add(consulta)
            if len(item["trechos"]) < 3 and oid not in {t["url"] for t in item["trechos"]}:
                item["trechos"].append(
                    {
                        "url": f"https://news.ycombinator.com/item?id={oid}",
                        "publicado_em": hit.get("created_at"),
                        "texto": limpar(hit.get("comment_text") or ""),
                    }
                )
    itens = []
    for fio, item in por_fio.items():
        item["comentarios_que_batem"] = len(contagem[fio])
        item["consultas"] = sorted(item["consultas"])
        itens.append(item)
    itens.sort(key=lambda i: i["comentarios_que_batem"], reverse=True)
    return {
        "nome": "hacker news, comentários",
        "ok": True,
        "erro": None,
        "nota": "comentarios_que_batem conta comentários distintos do fio que bateram nas consultas. Dois ou mais sugerem padrão; leia o fio.",
        "itens": itens[:12],
    }


def hn_ask(inicio: datetime) -> dict:
    ts = int(inicio.timestamp())
    filtro = urllib.parse.quote(f"created_at_i>{ts}")
    itens = []
    for consulta in ("AI", "LLM", "ChatGPT"):
        url = (
            "https://hn.algolia.com/api/v1/search?"
            f"query={urllib.parse.quote(consulta)}&tags=ask_hn"
            f"&numericFilters={filtro}&hitsPerPage=15"
        )
        bruto = json.loads(buscar(url))
        for hit in bruto.get("hits") or []:
            oid = str(hit.get("objectID") or "")
            if not oid or oid in {i["url"].rsplit("=", 1)[-1] for i in itens}:
                continue
            itens.append(
                {
                    "titulo": hit.get("title") or "",
                    "url": f"https://news.ycombinator.com/item?id={oid}",
                    "publicado_em": hit.get("created_at"),
                    "engajamento": {
                        "pontos": int(hit.get("points") or 0),
                        "comentarios": int(hit.get("num_comments") or 0),
                    },
                }
            )
    itens.sort(key=lambda i: i["engajamento"]["comentarios"], reverse=True)
    return {"nome": "ask hn", "ok": True, "erro": None, "itens": itens[:10]}


def reddit(inicio: datetime) -> dict:
    itens = []
    for sub in SUBS_REDDIT:
        url = (
            f"https://www.reddit.com/r/{sub}/search.json?"
            "q=AI&restrict_sr=1&sort=top&t=day&limit=10&raw_json=1"
        )
        try:
            bruto = json.loads(buscar(url))
        except Exception as exc:  # noqa: BLE001 - o Reddit costuma recusar robô
            return {
                "nome": "reddit",
                "ok": bool(itens),
                "erro": f"r/{sub}: sem acesso ({exc}). Os subs seguintes não foram tentados.",
                "itens": itens,
            }
        for filho in bruto.get("data", {}).get("children", []):
            dado = filho.get("data") or {}
            if "created_utc" not in dado:
                continue
            publicado = datetime.fromtimestamp(dado["created_utc"], timezone.utc)
            if publicado < inicio:
                continue
            itens.append(
                {
                    "sub": sub,
                    "titulo": dado.get("title") or "",
                    "url": "https://www.reddit.com" + dado.get("permalink", ""),
                    "publicado_em": iso(publicado),
                    "trecho": limpar(dado.get("selftext") or ""),
                    "engajamento": {
                        "pontos": int(dado.get("score") or 0),
                        "comentarios": int(dado.get("num_comments") or 0),
                    },
                }
            )
    return {"nome": "reddit", "ok": True, "erro": None, "itens": itens}


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinais públicos de dor da audiência.")
    parser.add_argument("--horas", type=int, default=24, help="Janela em horas, a partir de agora.")
    args = parser.parse_args()
    agora = datetime.now(timezone.utc)
    inicio = agora - timedelta(hours=args.horas)
    fontes = []
    for nome, coletor in (
        ("hacker news, comentários", lambda: hn_comentarios(inicio)),
        ("ask hn", lambda: hn_ask(inicio)),
        ("reddit", lambda: reddit(inicio)),
    ):
        try:
            fontes.append(coletor())
        except Exception as exc:  # noqa: BLE001
            fontes.append({"nome": nome, "ok": False, "erro": str(exc), "itens": []})
    print(
        json.dumps(
            {"agora": iso(agora), "inicio": iso(inicio), "horas": args.horas, "fontes": fontes},
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
