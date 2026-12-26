# /// script
# requires-python = ">=3.11"
# dependencies = ["queria", "pyyaml"]
# ///
"""語彙の約束を確かめる。

    uv run scripts/check.py

GIF と schema.org の語は Queria の公開データセット（gif・schemaorg）から引く。

- entities/ の name は重複せず、「国コード.」で始まること。世界共通（world.yml）は接頭辞なし
- former_names（前の名前）は重複せず、今の name とも重ならないこと
- kind は kinds.yml にある種類であること。level は country が 0、area が 1 以上の整数で、ほかの種類には無いこと
- 地域が別の地域に含まれる（containedInPlace）とき、相手の level のほうが小さいこと
- kinds.yml の種類は name が重複せず、日本語と英語の title・description を持ち、schema_org は schema.org の型であること
- 実体には日本語と英語の title・description、https の url、1 つ以上の形（forms）があること
- 形は digits（桁数）・letters（英字の文字数）・pattern（正規表現）のどれか 1 つを持ち、実体の中で重複せず、digits と letters は正の整数で、starts_with は digits より小さいこと
- 実体の relations の property は relations.yml にある名前、entity は entities/ にある別の実体であること
- relations.yml の関係には日本語と英語の title・description、同じ意味の語（same_as）があり、name は schema.org・ダブリンコア・W3C の ORG の語のどれかであること。
  どれにも無い名前は same_as の wikidata と、日本語と英語の reason を持つこと。same_as と inverse の schema.org の語は schemaorg.vocabulary.properties にあること
- 関係の sources には entities/ にある実体か wikidata の subject と objects、出典、日本語と英語の note があり、license は dataset のライセンスの 1 つであること
- 関係の sql は subject_id・object・object_id・valid_from・as_of・source_url を返し、subject_id・object・object_id の組が重複せず、ID の形が実体に合い、両端が同じでないこと
- sameAs（同じもの）の組は、主語が Wikidata の項目のものを除いて 1 対 1 であること
- identifiers.yml の番号の種類には、重複しない name・former_names、日本語と英語の title・publisher、https の url、正規表現の pattern、entity_id、reuse（never・none_found・reused・unknown）があること
- 番号の種類の name は小文字・数字・アンダースコアで、国の番号だけ「国コード.」で始まり、日本の番号は data_elements.csv にある名前であること。entities は entities/ にある実体であること
- ID の頭（番号の種類の name の「.」と「_」を「-」にしたもの）は、ほかの番号の種類の ID の頭の途中までと同じにならないこと
- history の sql は id・name・valid_from・valid_to を返し、id が pattern に合い、大文字と小文字を区別しなくても別の番号と重ならないこと。
  使われていない期間を挟んで、名前の違うものに同じ番号が付いていれば、失敗にすること（reuse が reused の種類と、same に書いた番号を除く）
- names の sql は id・name_ja・name_en を返し、id が重複せず pattern に合い、どの行にも name_ja か name_en があること。sample があれば、その条件に合う行だけを調べる
- data_elements.csv の entity は entities/ にある名前であること
- gif_term は gif.vocabulary.terms の同じ class にある語であること
- schema_org は schemaorg.vocabulary.properties にある語であること
- 語彙の語がある行の name は、GIF か schema.org の語を snake_case にしたものであること
- indicators/<name>.yml には日本語と英語の title・description・unit と、国ごとに 1 つの取り出し方（sources）か、実体ごとに 1 つの取り出し方（entities）があること
- entities の項目には entities/ にある実体、出典、日本語と英語の note・reason があり、others には出典と、日本語と英語の difference、
  kind（definition・estimate・revision）、usual_difference（差の割合の下限と上限）があること
- others の値と基準の値の差の割合は、時点が半年以内の組が 30 以上ある最新の年に、5% 点と 95% 点が usual_difference に収まり、中央の実体の値が基準の 5 分の 1 から 5 倍までにあること
- entities と others の sql は id・date・value を返し、id と date の組が重複せず、id が実体の形のどれかに合うこと
- sources の項目は area か areas のどちらか一方を持ち、国が項目の間で重複しないこと
- 取り出し方の sql は国ごとに 1 年に 1 行を返し（areas の項目では area・year・value の列を返し、areas の国すべてに値があること）、世界銀行の値との差が、直近の重なる 5 年の中央値で 5% 以内か、単位が % の指標では 0.5 ポイント以内であること
- 指標の aliases（ほかの呼び名）は、ほかの指標の title・aliases と重ならないこと
- データ項目の name と aliases はそれぞれ重複せず、互いに重ならないこと
- links/<実体>.yml のファイル名は entities/ にある実体で、各項目には重複しない name、日本語と英語の title・description・unit、table・key・order・example・sql があること
- links の table は sql に出てきて、key の列には Queria のカタログでその実体の name か former_names の印（entity）が付いていること
- links の sql は id の列と order・amount の列を返し、example の ID で 1 行以上を返すこと
- uses/<用途>.yml には日本語と英語の title・description があり、entity は entities/ にある実体、links はその実体の links/ にある name であること
"""

import csv
import os
import re
import statistics
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(name: str) -> list[dict]:
    with (ROOT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_entities() -> list[dict]:
    """entities/<国コード>.yml と world.yml の実体。日本を先に、ほかはファイル名の順に並べ、各実体に country を足す。"""
    import yaml

    files = sorted((ROOT / "entities").glob("*.yml"), key=lambda p: (p.stem != "jp", p.stem))
    return [{**e, "country": p.stem} for p in files for e in yaml.safe_load(p.read_text(encoding="utf-8"))]


def read_indicators() -> list[dict]:
    import yaml

    return [{**yaml.safe_load(p.read_text(encoding="utf-8")), "file": p.stem} for p in sorted((ROOT / "indicators").glob("*.yml"))]


def read_links() -> list[dict]:
    """links/<実体>.yml の項目。各項目に entity（ファイル名）を足す。"""
    import yaml

    return [{**link, "entity": p.stem} for p in sorted((ROOT / "links").glob("*.yml")) for link in yaml.safe_load(p.read_text(encoding="utf-8"))]


def read_relations() -> list[dict]:
    import yaml

    return yaml.safe_load((ROOT / "relations.yml").read_text(encoding="utf-8"))


def read_uses() -> list[dict]:
    import yaml

    return [{**yaml.safe_load(p.read_text(encoding="utf-8")), "file": p.stem} for p in sorted((ROOT / "uses").glob("*.yml"))]


def read_kinds() -> list[dict]:
    import yaml

    return yaml.safe_load((ROOT / "kinds.yml").read_text(encoding="utf-8"))


def read_identifiers() -> list[dict]:
    import yaml

    return yaml.safe_load((ROOT / "identifiers.yml").read_text(encoding="utf-8"))


REUSE = ("never", "none_found", "reused", "unknown")
SAME_IDENTIFIER = ("wikidata", "org_id", "iso_6523")
HISTORY_COLUMNS = ["id", "name", "valid_from", "valid_to"]
NAME_COLUMNS = ["id", "name_ja", "name_en"]


def id_head(name: str) -> str:
    return re.sub(r"[._]", "-", name) + "-"


def identifier_problems(identifiers: list[dict], entities: list[dict], element_names: list[str]) -> list[str]:
    names = [str(i.get("name")) for i in identifiers]
    entity_names, countries = {e["name"] for e in entities}, {e["country"] for e in entities} - {"world"}
    national = lambda n: n.split(".")[0] if "." in n else None
    heads = [id_head(n) for n in names]
    return [
        *(f"identifiers.yml: {n} が重複している" for n in duplicates([*names, *(f for i in identifiers for f in i.get("former_names") or [])])),
        *(f"{n}: 番号の種類の名前の付け方に合わない" for n in names if not re.fullmatch(r"([a-z]{2}\.)?[a-z][a-z0-9_]*", n) or national(n) not in {None, *countries}),
        *(f"{n}: data_elements.csv に {n[3:]} が無い" for n in names if national(n) == "jp" and n[3:] not in element_names),
        *(f"{i['name']}: title と publisher に ja と en が無い" for i in identifiers if not texts(i, ("title", "publisher"))),
        *(f"{i['name']}: url が https でない" for i in identifiers if not str(i.get("url", "")).startswith("https://")),
        *(f"{i['name']}: pattern が正規表現でない" for i in identifiers if not compiles(i.get("pattern"))),
        *(f"{i['name']}: entity_id が true か false でない" for i in identifiers if not isinstance(i.get("entity_id"), bool)),
        *(f"{i['name']}: reuse が {'・'.join(REUSE)} のどれかでない" for i in identifiers if i.get("reuse") not in REUSE),
        *(f"{i['name']}: same_as に {k} は書けない" for i in identifiers for k in i.get("same_as") or {} if k not in SAME_IDENTIFIER),
        *(f"{i['name']}: entities/ に {e} が無い" for i in identifiers for e in i.get("entities") or [] if e not in entity_names),
        *(f"{i['name']}: history に dates（changed か noticed）と sql が無い" for i in identifiers if "history" in i and not (i["history"].get("dates") in ("changed", "noticed") and i["history"].get("sql"))),
        *(f"{i['name']}: names に sql が無い" for i in identifiers if "names" in i and not (i["names"] or {}).get("sql")),
        *(f"identifiers.yml: ID の頭の {a} が {b} と区別できない" for a in heads for b in heads if a != b and b.startswith(a)),
    ]


def history_problems(connect, i: dict) -> list[str]:
    """履歴の sql を実行し、番号の形と、期間を空けて別の名前で再び使われた番号を調べる。"""
    name = i["name"]
    result = connect().sql(f"CREATE TEMP TABLE periods AS {i['history']['sql']}; FROM periods")
    if result.columns != HISTORY_COLUMNS:
        return [f"{name}: history の列が {', '.join(HISTORY_COLUMNS)} でない"]
    rows, ids, folded, bad = result.aggregate(
        f"count(*), count(DISTINCT id), count(DISTINCT lower(id)), count(*) FILTER (NOT coalesce(regexp_full_match(id, '{i['pattern']}'), false))"
    ).fetchall()[0]
    print(f"{name}: 履歴 {rows} 行、番号 {ids} 件", file=sys.stderr)
    reused = result.query(
        "periods",
        """SELECT id, before, name FROM (
            SELECT id, name, valid_from, lag(name) OVER w AS before, lag(valid_to) OVER w AS ended
            FROM periods WINDOW w AS (PARTITION BY id ORDER BY valid_from, valid_to NULLS LAST)
        ) WHERE valid_from > ended + 1 AND name IS DISTINCT FROM before ORDER BY id""",
    ).fetchall()
    return [
        *([f"{name}: history が 1 行も無い"] if not rows else []),
        *([f"{name}: pattern に合わない番号が {bad} 行ある"] if bad else []),
        *([f"{name}: 大文字と小文字だけが違う番号がある"] if folded != ids else []),
        *(f"{name}: {n} が、間を空けて別の名前で使われている（{before} → {after}）" for n, before, after in reused if i["reuse"] != "reused" and n not in (i["history"].get("same") or [])),
    ]


def name_problems(connect, i: dict) -> list[str]:
    """番号から名前を引く sql を実行し、1 つの番号に 1 つの名前が付いているかを調べる。"""
    name = i["name"]
    result = connect().sql(i["names"]["sql"])
    result = result.filter(i["names"]["sample"]) if "sample" in i["names"] else result
    if result.columns != NAME_COLUMNS:
        return [f"{name}: names の列が {', '.join(NAME_COLUMNS)} でない"]
    rows, ids, bad, unnamed = result.aggregate(
        f"""count(*), count(DISTINCT id), count(*) FILTER (NOT coalesce(regexp_full_match(id, '{i['pattern']}'), false)),
        count(*) FILTER (coalesce(nullif(trim(name_ja), ''), nullif(trim(name_en), '')) IS NULL)"""
    ).fetchall()[0]
    print(f"{name}: 名前 {rows} 件", file=sys.stderr)
    return [
        *([f"{name}: names が 1 行も無いか、id が重複している"] if not rows or ids != rows else []),
        *([f"{name}: names の id が pattern に合わない行が {bad} 行ある"] if bad else []),
        *([f"{name}: 名前の無い行が {unnamed} 行ある"] if unnamed else []),
    ]


def prefixed(e: dict) -> bool:
    return e["name"].startswith(f"{e['country']}.") if e["country"] != "world" else "." not in e["name"]


def kind_problems(entities: list[dict], kinds: list[dict], types: set[str]) -> list[str]:
    names = [k.get("name") for k in kinds]
    former = [n for e in entities for n in e.get("former_names") or []]
    levels = {e["name"]: e.get("level") for e in entities if e.get("kind") == "area"}
    ranked = lambda e: {"country": e.get("level") == 0, "area": isinstance(e.get("level"), int) and e["level"] >= 1}.get(e.get("kind"), "level" not in e)
    return [
        *(f"kinds.yml: {n} が重複している" for n in duplicates([str(n) for n in names])),
        *(f"kinds.yml: {k.get('name')} の title と description に ja と en が無い" for k in kinds if not texts(k)),
        *(f"kinds.yml: schema.org の型に {k['schema_org']} が無い" for k in kinds if "schema_org" in k and k["schema_org"] not in types),
        *(f"{e['name']}: kinds.yml に {e.get('kind')} が無い" for e in entities if e.get("kind") not in names),
        *(f"{e['name']}: level が kind の {e.get('kind')} に合わない" for e in entities if not ranked(e)),
        *(f"{n}: former_names が重複しているか、今の name と重なる" for n in {*duplicates(former), *({*former} & {e["name"] for e in entities})}),
        *(
            f"{e['name']}: 含まれる先の {r['entity']} の level が小さくない"
            for e in entities
            for r in e.get("relations") or []
            if r.get("property") == "containedInPlace" and r.get("entity") in levels and e["name"] in levels and ranked(e) and not levels[r["entity"]] < e["level"]
        ),
    ]


def texts(e: dict, keys: tuple[str, ...] = ("title", "description")) -> bool:
    return all(isinstance(e.get(k), dict) and e[k].get("ja") and e[k].get("en") for k in keys)


FORM_KEYS = ("digits", "letters", "pattern")


def form_pattern(f: dict) -> str:
    return f["pattern"] if "pattern" in f else f"[0-9]{{{f['digits']}}}" if "digits" in f else f"[A-Z]{{{f['letters']}}}"


def entity_pattern(e: dict) -> str:
    return "|".join(form_pattern(f) for f in e["forms"])


def compiles(pattern: object) -> bool:
    try:
        return bool(pattern) and bool(re.compile(str(pattern)))
    except re.error:
        return False


def form_problems(e: dict) -> list[str]:
    forms = e.get("forms") or []
    sizes = [(k, f[k]) for f in forms for k in FORM_KEYS if k in f]
    return [
        *([f"{e['name']}: forms が無い"] if not forms else []),
        *(f"{e['name']}: 形に {'・'.join(FORM_KEYS)} のどれか 1 つが無い" for f in forms if sum(k in f for k in FORM_KEYS) != 1),
        *(f"{e['name']}: pattern の {n} が正規表現でない" for k, n in sizes if k == "pattern" and not compiles(n)),
        *(f"{e['name']}: {k} の {n} が正の整数でない" for k, n in sizes if k != "pattern" and not (isinstance(n, int) and n > 0)),
        *(f"{e['name']}: {s} が重複している" for s in duplicates([f"{k} の {n}" for k, n in sizes])),
        *(f"{e['name']}: starts_with の {f['starts_with']} が digits より小さくない" for f in forms if "starts_with" in f and not (isinstance(f["starts_with"], int) and 0 < f["starts_with"] < f.get("digits", 0))),
        *(f"{e['name']}: {next((f[k] for k in FORM_KEYS if k in f), '')} の形の title に ja と en が無い" for f in forms if not (isinstance(f.get("title"), dict) and f["title"].get("ja") and f["title"].get("en"))),
    ]


def relation_problems(e: dict, entity_names: list[str], relation_names: list[str]) -> list[str]:
    relations = e.get("relations") or []
    return [
        *(f"{e['name']}: relations.yml に {r.get('property')} が無い" for r in relations if r.get("property") not in relation_names),
        *(f"{e['name']}: relations の {r.get('entity')} が entities/ に無いか、自分を指している" for r in relations if r.get("entity") not in entity_names or r["entity"] == e["name"]),
        *(f"{e['name']}: relations の {p} が重複している" for p in duplicates([f"{r.get('property')} {r.get('entity')}" for r in relations])),
    ]


SAME_AS = ("schema_org", "dcterms", "org", "wikidata", "wikidata_inverse")
RELATION_COLUMNS = ["subject_id", "object", "object_id", "valid_from", "as_of", "source_url"]


def vocabulary_relation_problems(r: dict, entity_names: list[str], schemaorg: set[str]) -> list[str]:
    name, same, sources = r.get("name"), r.get("same_as") or {}, r.get("sources") or []
    ends = {*entity_names, "wikidata"}
    standard = name in [same.get(k) for k in ("schema_org", "dcterms", "org")]
    terms = [t for t in (same.get("schema_org"), r.get("inverse") if same.get("schema_org") == name else None) if t]
    return [
        *([f"{name}: title と description に ja と en が無い"] if not texts(r) else []),
        *([f"{name}: same_as が無い"] if not same else []),
        *(f"{name}: same_as に {k} は書けない" for k in same if k not in SAME_AS),
        *(f"{name}: schema.org に {t} が無い" for t in terms if t not in schemaorg),
        *(f"{name}: {same[k]} が Wikidata のプロパティの形でない" for k in ("wikidata", "wikidata_inverse") if k in same and not re.fullmatch(r"P\d+", str(same[k]))),
        *([f"{name}: 標準の語に無い名前なので、same_as の wikidata と、ja と en の reason が要る"] if not standard and not ("wikidata" in same and texts(r, ("reason",))) else []),
        *([f"{name}: sources が無い"] if not sources else []),
        *(f"{name}: sources の {n} が entities/ に無い" for s in sources for n in [s.get("subject"), *(s.get("objects") or [None])] if n not in ends),
        *(f"{name} {s.get('subject')}: note に ja と en が無い" for s in sources if not texts(s, ("note",))),
        *(f"{name} {s.get('subject')}: source に title の ja と en、https の url が無い" for s in sources if not cited(s)),
        *(f"{name} {s.get('subject')}: {k} が無い" for s in sources for k in ("dataset", "license", "sql") if not s.get(k)),
    ]


def licenses(dataset: str) -> list[str]:
    import queria

    return [entry["id"] for entry in queria.info(dataset)["dataset"]["licenses"]]


def relation_value_problems(connect, r: dict, entities: list[dict]) -> list[str]:
    """関係の sql を実行する。両端の ID の形は、実体なら forms の桁数、Wikidata の項目なら Q と数字。"""
    shapes = {"wikidata": "Q[0-9]+"} | {e["name"]: entity_pattern(e) for e in entities}
    shape = shapes.get
    found = []
    for s in r["sources"]:
        label = f"{r['name']} {s['subject']} {s['dataset']}"
        known = " OR ".join(f"(object = '{n}' AND regexp_full_match(object_id, '{shape(n)}'))" for n in s["objects"])
        result = connect().sql(f"CREATE TEMP TABLE pairs AS {s['sql']}; FROM pairs")
        columns = result.columns
        found += [f"{label}: 列が {', '.join(RELATION_COLUMNS)} でない"] if columns != RELATION_COLUMNS else []
        if columns != RELATION_COLUMNS:
            continue
        rows, subjects, pairs, bad, loops, uncited = result.aggregate(
            f"""count(*), count(DISTINCT subject_id), count(DISTINCT (subject_id, object, object_id)),
            count(*) FILTER (NOT coalesce(regexp_full_match(subject_id, '{shape(s['subject'])}') AND ({known}), false)),
            count(*) FILTER (subject_id = object_id), count(*) FILTER (source_url IS NULL OR source_url NOT LIKE 'https://%')"""
        ).fetchall()[0]
        print(f"{label}: {subjects} 件から {rows} 本", file=sys.stderr)
        found += [f"{label}: 1 行も無いか、両端の組が重複している"] if not rows or pairs != rows else []
        found += [f"{label}: ID の形が合わない行が {bad} 行ある"] if bad else []
        found += [f"{label}: 両端が同じ行が {loops} 行ある"] if loops else []
        shared = result.aggregate("object, object_id, count(*) AS n").filter("n > 1").count("*").fetchall()[0][0]
        one_to_one = r["name"] != "sameAs" or s["subject"] == "wikidata" or (rows == subjects and not shared)
        found += [] if one_to_one else [f"{label}: 同じものを指す番号の組が 1 対 1 でない"]
        found += [f"{label}: source_url が無い行が {uncited} 行ある"] if uncited else []
        found += [f"{label}: {s['dataset']} のライセンスに {s['license']} が無い"] if s["license"] not in licenses(s["dataset"]) else []
    return found


def cited(s: dict) -> bool:
    source = s.get("source") or {}
    return texts(source, ("title",)) and str(source.get("url", "")).startswith("https://")


DIFFERENCE_KINDS = ("definition", "estimate", "revision")
UNIT_ERROR = 5  # 中央の実体の値が基準の何倍（何分の 1）を超えたら、桁か単位の間違いとみなすか


def is_range(r: object) -> bool:
    return isinstance(r, list) and len(r) == 2 and all(isinstance(x, int | float) for x in r) and r[0] <= r[1]


def difference_problems(connect, label: str, main: dict, other: dict) -> list[str]:
    """ほかの出典の値が、基準の値から普段の幅を超えて離れていないかを確かめる。

    2 つの sql は同じデータセットの違うバージョンを読むことがあるので、別々の接続でファイルに書き出してから比べる。
    """
    import duckdb

    low, high = other["usual_difference"]
    with tempfile.TemporaryDirectory() as folder:
        paths = [f"{folder}/{name}.parquet" for name in ("main", "other")]
        for s, path in zip((main, other), paths):
            connect().sql(s["sql"]).write_parquet(path)
        rows = duckdb.sql(f"""
            SELECT year(m.date) AS year, count(*) AS n, quantile_cont(o.value / m.value - 1, [0.05, 0.5, 0.95]) AS d
            FROM '{paths[0]}' m JOIN '{paths[1]}' o ON o.id = m.id AND abs(date_diff('day', o.date, m.date)) <= 183
            WHERE m.value > 0 AND o.value IS NOT NULL
            GROUP BY ALL HAVING n >= 30 ORDER BY year DESC LIMIT 1
        """).fetchall()
    if not rows:
        return [f"{label}: 基準の値と比べられる組が 30 に届かない"]
    year, n, (p5, p50, p95) = rows[0]
    print(f"{label}: {year} 年の {n} 件で、基準との差は {p5:+.1%}〜{p95:+.1%}（中央値 {p50:+.1%}）", file=sys.stderr)
    return [
        *([] if low <= p5 and p95 <= high else [f"{label}: 基準との差 {p5:+.1%}〜{p95:+.1%} が普段の幅 {low:+.1%}〜{high:+.1%} を超える"]),
        *([] if 1 / UNIT_ERROR <= p50 + 1 <= UNIT_ERROR else [f"{label}: 基準との差の中央値が {p50:+.1%} で、桁か単位が違うおそれがある"]),
    ]


def entity_source_problems(i: dict, entity_names: list[str]) -> list[str]:
    items = i.get("entities") or []
    others = [(e.get("entity"), o) for e in items for o in e.get("others") or []]
    return [
        *(f"{i['file']}: entities の {e.get('entity')} が entities/ に無い" for e in items if e.get("entity") not in entity_names),
        *(f"{i['file']}: entities の {n} が重複している" for n in duplicates([str(e.get("entity")) for e in items])),
        *(f"{i['file']} {e.get('entity')}: note・reason に ja と en が無い" for e in items if not texts(e, ("note", "reason"))),
        *(f"{i['file']} {n}: others の difference に ja と en が無い" for n, o in others if not texts(o, ("difference",))),
        *(f"{i['file']} {n}: others の kind が {'・'.join(DIFFERENCE_KINDS)} のどれでもない" for n, o in others if o.get("kind") not in DIFFERENCE_KINDS),
        *(f"{i['file']} {n}: usual_difference が [下限, 上限] でない" for n, o in others if not is_range(o.get("usual_difference"))),
        *(f"{i['file']} {n}: source に title の ja と en、https の url が無い" for n, s in [*((e.get("entity"), e) for e in items), *others] if not cited(s)),
        *(f"{i['file']} {n}: sql が無い" for n, s in [*((e.get("entity"), e) for e in items), *others] if not s.get("sql")),
    ]


def entity_value_problems(connect, i: dict, entities: list[dict]) -> list[str]:
    """entities と others の sql を実行する。データセットごとに読むバージョンが違うので、項目ごとに接続する。"""
    patterns = {e["name"]: entity_pattern(e) for e in entities}
    found = []
    for e in i.get("entities") or []:
        for s in [e, *(e.get("others") or [])]:
            label = f"{i['name']} {e['entity']} {s['source']['title']['ja']}"
            rows, ids, keys, bad = connect().sql(
                f"SELECT count(*), count(DISTINCT id), count(DISTINCT id || ' ' || date), count(*) FILTER (NOT regexp_full_match(id, '{patterns[e['entity']]}')) FROM ({s['sql']}) WHERE value IS NOT NULL"
            ).fetchall()[0]
            print(f"{label}: {ids} 件、{rows} 行", file=sys.stderr)
            found += [f"{label}: 値が無いか、id と date の組が重複している"] if not rows or keys != rows else []
            found += difference_problems(connect, label, e, s) if s is not e else []
            found += [f"{label}: id が {e['entity']} の形に合わない行が {bad} 行ある"] if bad else []
    return found


def areas_of(s: dict) -> list:
    """取り出し方が値を返す国。1 つなら area、同じ表と同じ定義で 2 つ以上なら areas に書く。"""
    return s["areas"] if "areas" in s else [s.get("area")]


def label_of(s: dict) -> str:
    return "・".join(map(str, areas_of(s)))


def indicator_problems(i: dict) -> list[str]:
    areas = [a for s in i.get("sources") or [] for a in areas_of(s)]
    return [
        *([f"{i['file']}: name がファイル名と違う"] if i.get("name") != i["file"] else []),
        *([f"{i['file']}: title・description・unit に ja と en が無い"] if not texts(i, ("title", "description", "unit")) else []),
        *([f"{i['file']}: sources と entities がどちらも無い"] if not areas and not i.get("entities") else []),
        *(f"{i['file']} {label_of(s)}: area と areas のどちらか一方だけを書く" for s in i.get("sources") or [] if ("area" in s) == ("areas" in s)),
        *(f"{i['file']}: area の {a} が大文字 2 文字の国コードでない" for a in areas if not re.fullmatch("[A-Z]{2}", str(a))),
        *(f"{i['file']}: area の {a} が重複している" for a in duplicates([str(a) for a in areas])),
        *(f"{i['file']} {label_of(s)}: note に ja と en が無い" for s in i.get("sources") or [] if not texts(s, ("note",))),
        *(f"{i['file']} {label_of(s)}: source に title の ja と en、https の url が無い" for s in i.get("sources") or [] if not cited(s)),
        *(f"{i['file']} {label_of(s)}: comparable が true か false でない" for s in i.get("sources") or [] if not isinstance(s.get("comparable", True), bool)),
    ]


def value_problems(con, i: dict) -> list[str]:
    """sql を実行し、世界銀行の値と比べる。世界銀行に値が無い地域は比べない。"""
    indicator_id = (i.get("same_as") or {}).get("worldbank", "").replace("'", "''")
    reference = con.sql(
        f"""SELECT c.iso2_code, o.year, o.value
        FROM worldbank.wdi.observations o JOIN worldbank.ppp.countries c USING (country_code)
        WHERE o.indicator_id = '{indicator_id}' AND o.value <> 0"""
    ).fetchall()
    found = []
    for s in i.get("sources") or []:
        column = "area" if "areas" in s else f"'{s['area']}'"
        fetched = con.sql(f"SELECT {column} AS area, year, value FROM ({s['sql']}) WHERE value IS NOT NULL").fetchall()
        for a in areas_of(s):
            rows = [(y, v) for area, y, v in fetched if area == a]
            values, expected = dict(rows), {y: v for area, y, v in reference if area == a}
            years = sorted(values.keys() & expected.keys())[-5:]
            gap = statistics.median(abs(values[y] / expected[y] - 1) for y in years) if years else 0
            points = statistics.median(abs(values[y] - expected[y]) for y in years) if years else 0
            close = gap <= 0.05 or (i["unit"]["en"] == "%" and points <= 0.5)
            print(f"{i['name']} {a}: {len(rows)} 年分、世界銀行との差 {f'{gap:.1%}' if years else '比べる値なし'}", file=sys.stderr)
            found += [f"{i['name']} {a}: 値が無いか、1 年に 2 行以上ある"] if not rows or len(values) != len(rows) else []
            found += [f"{i['name']} {a}: 世界銀行の値と {gap:.1%} 違う"] if not close else []
    return found


LINK_KEYS = ("table", "key", "order", "example", "sql")


def link_problems(link: dict, entity_names: list[str]) -> list[str]:
    label = f"{link['entity']}.{link.get('name')}"
    return [
        *([f"{label}: links/ のファイル名が entities/ に無い"] if link["entity"] not in entity_names else []),
        *([f"{label}: title・description・unit に ja と en が無い"] if not texts(link, ("title", "description", "unit")) else []),
        *(f"{label}: {k} が無い" for k in LINK_KEYS if not link.get(k)),
        *([f"{label}: table が sql に出てこない"] if str(link.get("table")) not in str(link.get("sql")) else []),
        *(f"{label}: caveats に ja と en が無い" for c in link.get("caveats") or [] if not (c.get("ja") and c.get("en"))),
    ]


def use_problems(use: dict, entity_names: list[str], links: list[dict]) -> list[str]:
    known = {link["name"] for link in links if link["entity"] == use.get("entity")}
    return [
        *([f"{use['file']}: name がファイル名と違う"] if use.get("name") != use["file"] else []),
        *([f"{use['file']}: title と description に ja と en が無い"] if not texts(use) else []),
        *([f"{use['file']}: entity の {use.get('entity')} が entities/ に無い"] if use.get("entity") not in entity_names else []),
        *([f"{use['file']}: links が無い"] if not use.get("links") else []),
        *(f"{use['file']}: links の {n} が links/{use.get('entity')}.yml に無い" for n in use.get("links") or [] if n not in known),
        *(f"{use['file']}: links の {n} が重複している" for n in duplicates(use.get("links") or [])),
    ]


def link_fact_problems(connect, link: dict, key_entity: str | None, names: list[str]) -> list[str]:
    """key の列の実体の印を確かめ、sql を example の ID で実行する。データセットごとに読むバージョンが違うので、項目ごとに接続する。"""
    label = f"{link['entity']}.{link['name']}"
    example = str(link["example"]).replace("'", "''")
    columns = ", ".join(f"count({c})" for c in ("id", link.get("amount")) if c)
    rows = connect().sql(f"SELECT {columns} FROM (SELECT * FROM ({link['sql']}) WHERE id = '{example}' ORDER BY {link['order']})").fetchall()[0][0]
    print(f"{label}: {link['example']} で {rows} 行", file=sys.stderr)
    return [
        *([f"{label}: {link['table']} の {link['key']} に entity: {link['entity']} が付いていない"] if key_entity not in names else []),
        *([f"{label}: example の {link['example']} で 1 行も返らない"] if not rows else []),
    ]


def key_entity(link: dict) -> str | None:
    """Queria のカタログで、key の列に付いている実体の名前。"""
    import queria

    dataset, schema, table = link["table"].split(".")
    return next((c.get("entity") for c in queria.columns(dataset, table) if c["schema_name"] == schema and c["name"] == link["key"]), None)


def snake(term: str) -> str:
    # gif.vocabulary.terms・schemaorg.vocabulary.properties の snake_case_name と同じ規則（height_CMT → height_cmt）
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", term).lower()


def candidates(e: dict) -> set[str]:
    return {snake(t) for t in (e["gif_term"], e["schema_org"]) if t}


def duplicates(values: list[str]) -> list[str]:
    return sorted({v for v in values if values.count(v) > 1})


def indicator_names(indicator: dict) -> list[str]:
    """The names an indicator is found by: its titles and aliases, compared without regard to case."""
    return sorted({n.lower() for n in [*(indicator.get("title") or {}).values(), *(indicator.get("aliases") or [])]})


def alias_problems(indicators: list[dict]) -> list[str]:
    return [f"indicators: 「{n}」が 2 つ以上の指標の title か aliases にある" for n in duplicates([n for i in indicators for n in indicator_names(i)])]


def problems(entities: list[dict], relation_names: list[str], elements: list[dict], gif: set[tuple[str, str]], schemaorg: set[str]) -> list[str]:
    entity_names = [e["name"] for e in entities]
    names = [e["name"] for e in elements]
    aliases = [a for e in elements for a in e["aliases"].split(";") if a]
    return [
        *(f"{n}: entity が重複している" for n in duplicates(entity_names)),
        *(f"{e['name']}: {e['country']}.yml の名前の付け方に合わない" for e in entities if not prefixed(e)),
        *(f"{e['name']}: title と description に ja と en が無い" for e in entities if not texts(e)),
        *(f"{e['name']}: url が https でない" for e in entities if not str(e.get("url", "")).startswith("https://")),
        *(p for e in entities for p in form_problems(e)),
        *(p for e in entities for p in relation_problems(e, entity_names, relation_names)),
        *(f"{e['name']}: entity の {e['entity']} が entities/ に無い" for e in elements if e["entity"] and e["entity"] not in entity_names),
        *(f"{e['name']}: GIF の {e['gif_class']} に {e['gif_term']} が無い" for e in elements if e["gif_term"] and (e["gif_class"], e["gif_term"]) not in gif),
        *(f"{e['name']}: schema.org に {e['schema_org']} が無い" for e in elements if e["schema_org"] and e["schema_org"] not in schemaorg),
        *(f"{e['name']}: {' か '.join(sorted(candidates(e)))} にする" for e in elements if candidates(e) and e["name"] not in candidates(e)),
        *(f"{n}: データ項目が重複している" for n in duplicates(names)),
        *(f"{a}: alias が重複している" for a in duplicates(aliases)),
        *(f"{a}: alias がデータ項目の name と重なっている" for a in sorted(set(aliases) & set(names))),
    ]


def vocabularies(con) -> tuple[set[tuple[str, str]], set[str]]:
    gif = {tuple(r) for r in con.sql("SELECT class_name, term_en FROM gif.vocabulary.terms").fetchall()}
    schemaorg = {r[0] for r in con.sql("SELECT name FROM schemaorg.vocabulary.properties").fetchall()}
    return gif, schemaorg


if __name__ == "__main__":
    import queria

    connect = lambda: queria.connect(token=os.environ.get("QUERIA_TOKEN") or None)
    con = connect()
    types = {r[0] for r in con.sql("SELECT name FROM schemaorg.vocabulary.types").fetchall()}
    indicators, entities, links, uses, relations = read_indicators(), read_entities(), read_links(), read_uses(), read_relations()
    identifiers, elements = read_identifiers(), read("data_elements.csv")
    identifier_shape = identifier_problems(identifiers, entities, [e["name"] for e in elements])
    gif, schemaorg = vocabularies(con)
    relation_names = [str(r.get("name")) for r in relations]
    entity_names = [e["name"] for e in entities]
    names_of = {e["name"]: [e["name"], *(e.get("former_names") or [])] for e in entities}
    shape = [*alias_problems(indicators), *(p for i in indicators for p in [*indicator_problems(i), *entity_source_problems(i, entity_names)])]
    link_shape = [
        *(p for link in links for p in link_problems(link, entity_names)),
        *(f"{n}: links の name が重複している" for n in duplicates([f"{link['entity']}.{link.get('name')}" for link in links])),
        *(p for use in uses for p in use_problems(use, entity_names, links)),
    ]
    relation_shape = [
        *(f"{n}: relations.yml の name が重複している" for n in duplicates(relation_names)),
        *(p for r in relations for p in vocabulary_relation_problems(r, entity_names, schemaorg)),
    ]
    found = [
        *kind_problems(entities, read_kinds(), types),
        *problems(entities, relation_names, elements, gif, schemaorg),
        *(identifier_shape or [p for i in identifiers if "history" in i for p in history_problems(connect, i)]),
        *(identifier_shape or [p for i in identifiers if "names" in i for p in name_problems(connect, i)]),
        *(relation_shape or [p for r in relations for p in relation_value_problems(connect, r, entities)]),
        *(shape or [p for i in indicators for p in [*value_problems(con, i), *entity_value_problems(connect, i, entities)]]),
        *(link_shape or [p for link in links for p in link_fact_problems(connect, link, key_entity(link), names_of[link["entity"]])]),
    ]
    print("\n".join(found) or "ok", file=sys.stderr)
    sys.exit(1 if found else 0)
