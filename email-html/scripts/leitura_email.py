#!/usr/bin/env python3
"""Tamanho do corpo dos e-mails a partir de como o seu público lê.

Entrada: um JSON agregado, sem dado pessoal, com o tamanho de letra em uso por dispositivo (de um botão A−/A+, de
uma preferência de acessibilidade, de uma pesquisa). Formato:
  {"dispositivos": {"desktop": {"media_pct": 112, "amostras": 340}, "celular": {"media_pct": 108, "amostras": 910}}}
media_pct = média do zoom em uso (100 = tamanho padrão do seu site).

Regra: corpo do e-mail = tamanho do corpo do seu site (padrão 17 px, entrelinha 1,75; ajuste com --site-px) × média do
zoom em uso, por dispositivo, arredondado e limitado a 16–21 px. Com menos de 200 amostras no dispositivo, fica o padrão.
Saída: $PROJETO_RAIZ/leitura-email.json (ou --saida), que o molde.py lê. Sem o arquivo, o corpo é 17 px.
Uso: python3 leitura_email.py --entrada medicao.json [--site-px 17] [--saida caminho] [--seco]
Depois: rodar gerar_modelos.py."""
import argparse, json, os, sys, datetime
from pathlib import Path

MIN_AMOSTRAS = 200


def px(media, amostras, base):
    if not media or amostras < MIN_AMOSTRAS:
        return base
    return max(16, min(21, round(base * media / 100)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", required=True, help="JSON agregado de medição (ver o formato no topo do arquivo)")
    ap.add_argument("--site-px", type=int, default=17)
    ap.add_argument("--saida", default=str(Path(os.environ.get("PROJETO_RAIZ") or Path.cwd()) / "leitura-email.json"))
    ap.add_argument("--seco", action="store_true", help="só mostra, não grava")
    a = ap.parse_args()
    disp = json.loads(Path(a.entrada).read_text(encoding="utf-8")).get("dispositivos", {})

    def d(k):
        v = disp.get(k, {})
        return v.get("media_pct"), v.get("amostras", 0)
    desk, cel = d("desktop"), d("celular")
    out = {
        "atualizado_em": datetime.date.today().isoformat(),
        "site": {"corpo_px": a.site_px, "entrelinha": 1.75},
        "medicao": disp,
        "email": {"corpo_px": px(*desk, a.site_px), "corpo_px_celular": px(*cel, a.site_px), "entrelinha": 1.7},
        "regra": f"corpo = {a.site_px} px × média do tamanho em uso; mínimo {MIN_AMOSTRAS} amostras por dispositivo; limite 16–21 px",
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if not a.seco:
        Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("gravado em", a.saida, file=sys.stderr)


if __name__ == "__main__":
    main()
