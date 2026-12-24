# /// script
# requires-python = ">=3.11"
# dependencies = ["queria", "pyyaml"]
# ///
"""語彙の約束を確かめる。

    uv run scripts/check.py

GIF と schema.org の語は Queria の公開データセット（gif・schemaorg）から引く。

- entities/ の name は重複せず、日本（jp.yml）は接頭辞なし、ほかの国は「国コード.」で始まること
- 実体には日本語と英語の title・description、https の url、1 つ以上の形（forms）があること
- 形の digits は正の整数で実体の中で重複せず、starts_with は digits より小さいこと
- relations の property は schemaorg.vocabulary.properties にある語、entity は entities/ にある別の実体であること
- relations の digits は、その実体のどの形の桁数よりも小さく、相手の実体の形にある桁数であること
- data_elements.csv の entity は entities/ にある名前であること
- gif_term は gif.vocabulary.terms の同じ class にある語であること
- schema_org は schemaorg.vocabulary.properties にある語であること
- 語彙の語がある行の name は、GIF か schema.org の語を snake_case にしたものであること
- データ項目の name と aliases はそれぞれ重複せず、互いに重ならないこと
"""

import csv
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(name: str) -> list[dict]:
    with (ROOT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_entities() -> list[dict]:
    """entities/<国コード>.yml の実体。日本を先に、ほかの国はコード順に並べ、各実体に country を足す。"""
    import yaml

    files = sorted((ROOT / "entities").glob("*.yml"), key=lambda p: (p.stem != "jp", p.stem))
    return [{**e, "country": p.stem} for p in files for e in yaml.safe_load(p.read_text(encoding="utf-8"))]


def prefixed(e: dict) -> bool:
    return e["name"].startswith(f"{e['country']}.") if e["country"] != "jp" else "." not in e["name"]


def texts(e: dict) -> bool:
    return all(isinstance(e.get(k), dict) and e[k].get("ja") and e[k].get("en") for k in ("title", "description"))


def form_problems(e: dict) -> list[str]:
    forms = e.get("forms") or []
    digits = [f.get("digits") for f in forms]
    return [
        *([f"{e['name']}: forms が無い"] if not forms else []),
        *(f"{e['name']}: digits の {d} が正の整数でない" for d in digits if not (isinstance(d, int) and d > 0)),
        *(f"{e['name']}: digits の {d} が重複している" for d in duplicates(digits)),
        *(f"{e['name']}: {f['digits']} 桁の starts_with が digits より小さくない" for f in forms if "starts_with" in f and not (isinstance(f["starts_with"], int) and 0 < f["starts_with"] < f["digits"])),
        *(f"{e['name']}: {f.get('digits')} 桁の title に ja と en が無い" for f in forms if not (isinstance(f.get("title"), dict) and f["title"].get("ja") and f["title"].get("en"))),
    ]


def relation_problems(e: dict, forms: dict[str, set[int]], schemaorg: set[str]) -> list[str]:
    own = forms[e["name"]]
    relations = e.get("relations") or []
    return [
        *(f"{e['name']}: schema.org に {r.get('property')} が無い" for r in relations if r.get("property") not in schemaorg),
        *(f"{e['name']}: relations の {r.get('entity')} が entities/ に無いか、自分を指している" for r in relations if r.get("entity") not in forms or r["entity"] == e["name"]),
        *(f"{e['name']}: relations の digits の {r['digits']} が {r.get('entity')} の形に無いか、自分の形より短くない" for r in relations if "digits" in r and (r["digits"] not in forms.get(r.get("entity"), set()) or not all(r["digits"] < d for d in own))),
        *(f"{e['name']}: relations の {p} が重複している" for p in duplicates([f"{r.get('property')} {r.get('entity')}" for r in relations])),
    ]


def snake(term: str) -> str:
    # gif.vocabulary.terms・schemaorg.vocabulary.properties の snake_case_name と同じ規則（height_CMT → height_cmt）
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", term).lower()


def candidates(e: dict) -> set[str]:
    return {snake(t) for t in (e["gif_term"], e["schema_org"]) if t}


def duplicates(values: list[str]) -> list[str]:
    return sorted({v for v in values if values.count(v) > 1})


def problems(entities: list[dict], elements: list[dict], gif: set[tuple[str, str]], schemaorg: set[str]) -> list[str]:
    entity_names = [e["name"] for e in entities]
    names = [e["name"] for e in elements]
    forms = {e["name"]: {f.get("digits") for f in e.get("forms") or []} for e in entities}
    aliases = [a for e in elements for a in e["aliases"].split(";") if a]
    return [
        *(f"{n}: entity が重複している" for n in duplicates(entity_names)),
        *(f"{e['name']}: {e['country']}.yml の名前の付け方に合わない" for e in entities if not prefixed(e)),
        *(f"{e['name']}: title と description に ja と en が無い" for e in entities if not texts(e)),
        *(f"{e['name']}: url が https でない" for e in entities if not str(e.get("url", "")).startswith("https://")),
        *(p for e in entities for p in form_problems(e)),
        *(p for e in entities for p in relation_problems(e, forms, schemaorg)),
        *(f"{e['name']}: entity の {e['entity']} が entities/ に無い" for e in elements if e["entity"] and e["entity"] not in entity_names),
        *(f"{e['name']}: GIF の {e['gif_class']} に {e['gif_term']} が無い" for e in elements if e["gif_term"] and (e["gif_class"], e["gif_term"]) not in gif),
        *(f"{e['name']}: schema.org に {e['schema_org']} が無い" for e in elements if e["schema_org"] and e["schema_org"] not in schemaorg),
        *(f"{e['name']}: {' か '.join(sorted(candidates(e)))} にする" for e in elements if candidates(e) and e["name"] not in candidates(e)),
        *(f"{n}: データ項目が重複している" for n in duplicates(names)),
        *(f"{a}: alias が重複している" for a in duplicates(aliases)),
        *(f"{a}: alias がデータ項目の name と重なっている" for a in sorted(set(aliases) & set(names))),
    ]


def vocabularies() -> tuple[set[tuple[str, str]], set[str]]:
    import queria

    con = queria.connect(token=os.environ.get("QUERIA_TOKEN") or None)
    gif = {tuple(r) for r in con.sql("SELECT class_name, term_en FROM gif.vocabulary.terms").fetchall()}
    schemaorg = {r[0] for r in con.sql("SELECT name FROM schemaorg.vocabulary.properties").fetchall()}
    return gif, schemaorg


if __name__ == "__main__":
    found = [
        *problems(read_entities(), read("data_elements.csv"), *vocabularies()),
    ]
    print("\n".join(found) or "ok", file=sys.stderr)
    sys.exit(1 if found else 0)
