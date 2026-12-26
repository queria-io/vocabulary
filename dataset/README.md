# データの語彙

[queria-io/vocabulary](https://github.com/queria-io/vocabulary) の語彙を、SQL で検索できるテーブルにしたデータセットです。正本は GitHub の YAML と CSV で、main にマージするたびにこのデータセットを作り直します。語彙の直しや追加は GitHub の PR で受け付けます。

## 使い方

法人番号から名前を引く SQL:

```sql
SELECT names_sql FROM vocabulary.terms.identifiers WHERE name = 'jp.legal_entity_number';
```

学校とつながりのある実体:

```sql
SELECT relation, related_entity FROM vocabulary.terms.entity_relations WHERE entity = 'jp.school';
```

日本の人口を取り出す SQL と出典:

```sql
SELECT source_title, sql
FROM vocabulary.terms.indicator_sources
WHERE indicator = 'population' AND list_contains(country_codes, 'JP');
```

## 収録範囲の注意

- 会社や市区町村の 1 件ずつの一覧や、指標の値は入っていません。取り出す SQL を、元のデータセットに対して実行してください
- SQL は毎日検査していますが、読む先のデータセットが更新された直後は動かないことがあります
- 用途ごとに事実を並べた `links/` と `uses/` は入っていません
- ライセンスは CC0 です。SQL で取り出すデータには、元のデータセットのライセンスが付きます

## ビルド

```bash
git clone https://github.com/queria-io/dataset-shared.git shared
uv sync
scripts/build.sh
```
