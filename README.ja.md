# vocabulary

[English](README.md)

オープンデータの列に、共通の名前と意味を与えるための語彙。日本から始めている。名前が違う列でも、
同じものを指していればここで結ぶ。1 つのツール専用ではない。[tabledoc](https://github.com/queria-io/tabledoc) と
Queria がここを読む。国・自治体・企業の誰でも PR で提案できる。

## ファイル

- `entities/<国コード>.yml`: 実体の語彙。列が「何を識別するか」（都道府県・市区町村・地域メッシュ・法人など）。
  国ごとに ISO 3166-1 alpha-2 のコードでファイルを分ける（`jp.yml`・`au.yml`）。
  識別する実体が同じ列どうしは、コードの形（桁数）が違っても結合できる。実体は結合のキーになるコードの列に付け、名前の列には付けない
- `entities/world.yml`: 特定の国に属さない実体の語彙（国・地域、病気、水産物の種）
- `kinds.yml`: 国をまたいで共通の種類（国・地域・会社など）。実体は `kind` にどれか 1 つを書く
- `data_elements.csv`: データ項目の語彙。列が「何を表すか」と、その標準の名前。
  ISO/IEC 11179 のデータ項目（data element）にあたる
- `indicators/<指標>.yml`: 指標の語彙。人口や失業率など、国ごとに表も単位も違う統計を、同じ指標として取り出す方法
- `identifiers.yml`: 番号の種類の語彙。法人番号や学校コードなどの名前と、エンティティの ID の作り方
- `relations.yml`: 実体と実体の関係の語彙。「施設が市区町村にある」「会社に親会社がある」のような関係の名前と、関係を取り出す SQL、出典、ライセンス
- `links/<実体>.yml`: 実体についての事実の語彙。「法人が決算を開示している」のように、実体とテーブルを結ぶ
- `uses/<用途>.yml`: 用途の語彙。ある用途で見る事実を、`links/` から選んで並べたもの
- `dataset/`: 上のファイルを SQL で検索できるテーブルにするデータセット（Queria の `vocabulary`）。main にマージすると作り直す。語彙はここではなく上のファイルで直す

例えば `prefecture_code`（都道府県コード）の実体は `jp.prefecture`。`prefecture`（都道府県名）は名前の列なので実体を持たない。

## data_elements.csv の列

- `name`: 列名。日本の公的データで使う名前
- `title`: 日本語名。GIF の項目名、無ければ IMI の語
- `schema_org`: schema.org のプロパティ名
- `gif_class`・`gif_term`: GIF のクラスと英語名。GIF の URI は v2.4 時点で暫定なので組で指す
- `imi_term`: IMI コア語彙の語。URI は `http://imi.go.jp/ns/core/rdf#` に続けたもの
- `entity`: この項目が識別する実体（`entities/` の `name`）。識別に使わない項目は空
- `type`・`format`: 型と値の形
- `aliases`: 同じ項目を指す、ほかの列名（`;` 区切り）
- `note`: 判断の理由

## 実体

`entities/<国コード>.yml` の実体は次を持つ。

- `name`: 列がこの実体を持つと示すときに書く名前。国コード（ISO 3166-1 の 2 文字、小文字）とドットで始める（`jp.city`・`us.cik`）。国に属さない実体（`world.yml` の `country`・`disease` など）だけ、国コードを付けない
- `former_names`（任意）: 前の名前。`jp.city` は `city` だった。列の印に前の名前が残っていることがあるので、読む側は今の名前と同じものとして扱う。新しい列には書かない
- `kind`: 国をまたいで共通の種類。`kinds.yml` の `name` から選ぶ（`country`・`area`・`organization`・`place`・`product`・`legislation`・`project`・`grid`・`postal_code`・`disease`）
- `level`: 地域（`area`）の広さの順。国を 0 とし、国の直下を 1、その下を 2 と数える。区切り方が違う 2 つが同じ数になることがある（`jp.town` と `jp.small_area`）。国が違えば、同じ数でも広さや人口の規模は同じとは限らない
- `title`・`description`: 日本語（`ja`）と英語（`en`）
- `aliases`: 実体のほかの呼び名。検索で見つけるのに使う
- `url`: コード体系を定めているページ
- `forms`: コードの形。`title` と、`digits`（桁数）、英字のコードなら `letters`（文字数）、英字と数字が混ざるか桁数が決まっていないコードなら `pattern`（正規表現。値の全体に合う形）のどれか 1 つを持つ。`starts_with` は、先頭の桁がその桁数のコードであることを示す
  （6 桁の `jp.city` のコードの先頭 5 桁は 5 桁のコード）。形の違う列は、その桁数で結合できる
- `relations`（任意）: ほかの実体とのつながり。`property` に `relations.yml` の関係の名前、`entity` に相手の実体を書く。
  書くのはつながりがあることだけ。合併や区の再編でコードは変わるので、結合はコードの先頭の桁を切り出さず、
  使う時点の両方のコードを持つ表で行う

```yaml
- name: jp.postal_code
  former_names: [postal_code]
  kind: postal_code
  title: { ja: "郵便番号", en: "Postal code" }
  description:
    ja: "7 桁の郵便番号で区域を識別する列"
    en: "Identifies an area by its 7-digit postal code"
  aliases: ["zipcode", "zip code"]
  url: https://www.post.japanpost.jp/zipcode/
  forms:
    - digits: 7
      title:
        ja: "ハイフンなしの郵便番号"
        en: "Postal code without the hyphen"
```

日本の実体のつながり:

```mermaid
graph LR
  jp.legal_entity -->|location| jp.city
  jp.town -->|containedInPlace| jp.city
  jp.small_area -->|containedInPlace| jp.city
  jp.school -->|containedInPlace| jp.city
  jp.station -->|containedInPlace| jp.city
  jp.medical_institution -->|containedInPlace| jp.city
  jp.city -->|containedInPlace| jp.prefecture
```

`jp.legal_entity` の `location` は登記上の本店の所在地で、店舗や工場の場所ではない。`jp.mesh` は市区町村の境をまたぐので、`jp.city` とのつながりを持たない。

```yaml
- name: jp.small_area
  relations:
    - { property: containedInPlace, entity: jp.city }
```

`country` の 2 文字と 3 文字のコードは、先頭の文字がそろうとは限らない（`DK` と `DNK`）。形の違う列は、両方のコードを持つ表で結合する。
Queria では `un_population.prospects.locations` が両方を持つ。

```sql
SELECT p.name, l.country_code
FROM foursquare.places.world_places AS p
JOIN un_population.prospects.locations AS l ON l.iso2_code = p.country
```

読む側は、日本を先に、ほかのファイルを名前の順に並べる。

コードの値は、実体の名前と組にして使う。日本の `jp.city` にも、ほかの国の地域のコードにも 5 桁のものがあり、値だけでは区別できない。

## 番号の種類と ID

`identifiers.yml` は、法人番号や学校コードのように、公的な機関や国際機関が付けた番号の種類の一覧。
会社や駅などのエンティティの ID は、新しい番号を振らずに、この番号から作る。

- `name`: 番号の種類の名前。国の番号は、国コードとドットに、番号の正式な名前を続ける（`jp.legal_entity_number`）。日本の番号の名前は `data_elements.csv` の `name` と同じ。世界共通の番号には国コードを付けない（`lei`）。正式な名前があればそれを使い（`gers`）、無い番号は、番号を出しているサービスの名前にする（`wikidata`）
- `former_names`（任意）: 前の名前
- `title`・`url`: 日本語と英語の名前と、番号の説明があるページ
- `publisher`: 番号を付けている機関。1 つの機関が何種類も番号を付け、機関の名前や担当も変わるので、`name` と ID には入れない
- `pattern`: ID に使う書き方の正規表現
- `entities`（任意）: この番号で識別する実体（`entities/` の `name`）
- `entity_id`: ID に使うかどうか。1 つの番号が複数のものに付くことのある番号や、対象が変わることのある番号は `false` にし、ほかの番号への変換だけに使う
- `same_as`（任意）: ほかの一覧での名前。Wikidata のプロパティ（`wikidata`）、[org-id.guide](https://org-id.guide/) のコード（`org_id`）、ISO 6523 の番号（`iso_6523`）
- `reuse`: 同じ番号が別のものに使い回されるか。`never`（付ける機関が使い回さないと定めている）、`none_found`（公開データで調べて見つからなかった）、`reused`（使い回された例がある）、`unknown`（調べていない）
- `history`（任意）: 番号の履歴の取り出し方
- `names`（任意）: 番号から名前を引く方法

### ID の書き方

ID は、番号の種類の名前と番号を `-` でつないだもの。番号の種類の名前の `.` と `_` は `-` にし、番号は元の書き方のままにする。
ID から引くときは、大文字と小文字を区別しない。

- 東京都: `jp-local-government-code-130001`
- 東京駅: `jp-station-group-code-` と 6 桁のコード
- 日本: `iso-3166-1-JP`
- 2 型糖尿病: `icd-10-E11`
- Wikidata の項目: `wikidata-Q42`

ID の頭の部分は、何の番号かを示すもので、エンティティの種類ではない。町が市になるなどして種類が変わっても、番号が同じなら ID は変わらない。

都道府県の 2 桁と市区町村の 5 桁のコードは、全国地方公共団体コードの別の書き方なので、検査数字を付けた 6 桁に直して ID にする。国の 3 文字のコードは 2 文字に直す。

### 番号が 2 つ以上あるとき

- `entity_id` が `true` の番号のうち、`identifiers.yml` で先に書いたものを ID に使う。ほかの番号からも、同じエンティティを引けるようにする
- 市区町村と都道府県は、全国地方公共団体コードと法人番号の両方を持つので、全国地方公共団体コードを使う
- 同じ種類の番号を 2 つ持つときは、小さいほうを使う。医科と歯科で医療機関コードが分かれる病院では、医科のコードになる
- 公的な番号の無い店や施設は Overture Maps の ID、それも無ければ Wikidata の項目 ID を使う。どちらも無いものだけ、Queria の場所の ID を使う

### 種類が 2 つ以上あるとき

1 つのエンティティが複数の種類に入ってもよい。種類は ID に書かず、そのエンティティが持つ番号から決める。
番号の種類の `entities` にある実体の `kind` を、同じものを指す番号の全部について集めたものが、そのエンティティの種類になる。
同じものを指す番号の組は、`relations.yml` の `sameAs` の `sql` で引く。

- つくば市は、団体コードを持つので地域（`area`）、法人番号も持つので会社・団体（`organization`）でもある。ID は団体コードのほうの 1 つだけ
- 政令指定都市の区は、団体コードはあるが法人番号は無いので、地域だけ
- 大学と、大学を運営する学校法人は、別のエンティティ。法人番号は学校法人のものなので、大学の種類には足さない

`sameAs` のうち `subject` が `wikidata` の行は、種類を決めるのに使わない。Wikidata では、学校と学校法人のように別のものが 1 つの項目にまとまっていることがある。

### 番号から名前を引く

`names` の `sql` は `id`・`name_ja`・`name_en` を、1 つの番号に 1 行で返す。今は使われていない番号も含み、名前はいちばん新しいもの。
元のデータに日本語か英語の片方しか無いときは、もう片方が NULL になる。訳した名前は入れない。行が無い番号は、実在しないか、元のデータに載っていない。
`sample` は検査で調べる行を絞る条件で、名前を引くときには使わない。

例えば、番号が `082201` の市区町村の名前:

```sql
SELECT name_ja FROM (/* jp.local_government_code の names の sql */) WHERE id = '082201'
```

### 番号の履歴

今の一覧は 1 つの番号に 1 行とし、履歴は別のテーブルに、1 つの番号の 1 つの期間を 1 行として持つ。列は番号・名前・始まりの日・終わりの日・引き継いだ先の番号に絞る。

`history` の `sql` は `id`・`name`・`valid_from`・`valid_to` を返す。`dates` は日付の意味で、`changed` は元データに書かれた変更日、`noticed` は一覧を前の回と比べて変化に気づいた日か、掲載された年度。
`noticed` の日付を、変更日として使わない。

使われていない期間を挟んで、同じ番号が別の名前で使われていれば、検査が失敗する。人が確かめて、同じものの名前が変わっただけなら `same` に番号を足す。
別のものに使い回されていたら `reuse` を `reused` にし、前のものの ID の末尾に、使われた最後の年を付ける。国コードの `CS` は、チェコスロバキアに使われた後、2003 年にセルビア・モンテネグロに付けられた。チェコスロバキアは `iso-3166-1-CS-1993` になる。
期間が空かない使い回しは名前の変更と区別できないので、この検査では見つからない。

### 統計のまとまり

統計の品目には、「まぐろ類」や「糖尿病」のように、いくつかのものをまとめたものがある。

- 番号の体系がそのまとまり自体に番号を付けていて、含む範囲も同じなら、その番号を使う。ICD-10 の中間分類「糖尿病」は `icd-10-E10-E14`
- 番号が無いか、含む範囲が違うまとまりには、ID を付けない。含まれるものの 1 つや、近い番号を代わりに使わない。日本の漁業の統計の「まぐろ類」は、ASFIS の `TUS`（True tunas NEI）と同じにしない。`TUS` の値は、種まで分からない分だけだからである
- ID の無いまとまりは統計の品目として扱い、含まれるものの番号を列に持つ。`e_stat.code.icd10_disease_categories` は、疾病分類の項目ごとに、含む ICD-10 のコードを持つ

## 関係

`relations.yml` は、関係ごとに次を持つ。

- `name`: 関係の名前。schema.org、ダブリンコア（`dcterms`）、W3C の [ORG](https://www.w3.org/TR/vocab-org/)（`org`）の順に、意味の合う語を探して使う。どれにも無いときだけ、Wikidata のプロパティの英語名を lowerCamelCase にして使う
- `inverse`（任意）: 向きを逆にした関係の名前
- `title`・`description`: 日本語（`ja`）と英語（`en`）
- `same_as`: 同じ意味の語。`schema_org`・`dcterms`・`org` と、Wikidata のプロパティ（`wikidata`、向きが逆のものは `wikidata_inverse`）
- `reason`（任意）: schema.org の語を使わなかった理由。どの標準にも無い名前では必ず書く
- `sources`: 関係の取り出し方。同じ種類の両端に出典が 2 つ以上あるときは、先に書いたものを正とし、後のものは先の出典に無い関係を補うのに使う
  - `subject`・`objects`: 関係の両端。`entities/` の実体の `name`。`jp.school`・`jp.station`・`jp.medical_institution` の ID が分からない施設や駅などは `wikidata` と書き、ID に Wikidata の項目 ID（`Q` で始まる番号）を使う
  - `dataset`: 原典を取り込んだ Queria のデータセット
  - `license`: 原典の利用条件。`dataset` に書かれたライセンスの ID から選ぶ
  - `source`・`note`: 指標の `sources` と同じ
  - `sql`: 今も続いている関係を 1 行に 1 本返す SQL

`sql` が返す列:

- `subject_id`・`object`・`object_id`: 主語の ID、相手の実体の名前、相手の ID。この 3 つの組で 1 行
- `valid_from`: 関係が始まった日。`isReplacedBy` では引き継いだ日。分からないときは NULL
- `as_of`: その関係が書かれた資料の時点。分からないときは NULL
- `source_url`: その関係が書かれたページ。1 本ずつのページが無いときは、配布元のページ

出典とライセンスは、行ごとに書かずに `sources` の項目に 1 回だけ書く。2 つ以上の出典を合わせて使うときは、どの出典の行かを残す。

```sql
-- 病院や駅などを運営する法人を、出典とライセンスつきで取り出す
SELECT r.*, 'operator' AS relation, 'Wikidata' AS source, 'CC0-1.0' AS license
FROM (/* relations.yml の operator の sql */) AS r
WHERE r.object = 'jp.legal_entity'
```

業種・上場市場などの分類と、創業者・代表者など個人とのつながりは、関係として書かない。

## 指標

`indicators/<指標>.yml` は 1 ファイルに 1 指標を書く。

- `name`: 指標の名前。ファイル名と同じ
- `title`・`description`・`unit`: 日本語（`ja`）と英語（`en`）。`unit` は取り出した後の単位
- `aliases`（任意）: 指標のほかの呼び名（「賃金」「給料」）。検索で見つけるのに使う。ほかの指標の `title`・`aliases` と重ねない
- `same_as`（任意）: 同じ指標を指す、ほかの一覧の ID。`worldbank` は World Development Indicators、
  `data_commons` は Data Commons の StatisticalVariable
- `sources`: 地域ごとの取り出し方
  - `area`: 国・地域。ISO 3166-1 alpha-2 の大文字のコード。欧州連合は `EU`
  - `areas`: `area` の代わりに書く国の一覧。国際機関の表のように、1 つの SQL で多くの国を同じ定義のまま取り出せるときに使う。`sql` は `area`（国のコード）・`year`・`value` を返し、一覧に書いた国の行だけを使う
  - `sql`: `year`（年）と `value`（値）を 1 年に 1 行返す SQL。Queria の公開データセットから、その国の統計機関の表を読む。無いときは OECD などの国際機関の表を読み、`note` に書く
  - `source`: 出典。`title` は配布元と統計の名前、`url` は配布元のサイトのページ
  - `note`: 時点や対象の年齢など、ほかの地域と定義が違うところ
  - `comparable`（任意）: 定義の違いが大きく、ほかの地域と同じ図に並べられないときに `false`
- `entities`: 国・市区町村・会社など、同じ種類の実体をまとめて引く取り出し方。1 つの実体に、基準にする出典を 1 つ決めて書く
  - `entity`: `entities/` の実体の `name`
  - `sql`: `id`（実体の ID）・`date`（時点か決算期の末日）・`value`（値）を返す SQL。`id` と `date` の組で 1 行
  - `source`・`note`: `sources` と同じ
  - `reason`: その出典を基準にした理由
  - `others`（任意）: 同じ指標のほかの出典。`source` と `sql` のほかに、値が違う理由を `difference` に書く
    - `kind`: 値が違う理由の種類。`definition`（数える対象や範囲が違う）、`estimate`（公表値の無い年や地域を計算で埋めた推計）、`revision`（同じ統計の、訂正や改定の前の値）
    - `usual_difference`: 基準の出典との差の割合の、普段の幅。[下限, 上限] で書く。`[-0.03, 0.08]` は、基準の値より 3% 小さい値から 8% 大きい値まで。`scripts/check.py` は、9 割の実体がこの幅に入るかと、中央の実体の値が基準の 5 分の 1 から 5 倍までにあるかを確かめる。幅が広い項目でも、単位の変更に気づける。個別の地域の事情でなく、出典の読み違いや単位の変更に気づくための検査

`sources` と `entities` は、どちらか一方だけでもよい。基準の出典は、指標の定義に合うこと、すべての対象に値があること、細かい地域の合計が広い地域の値に一致すること、一緒に使う指標と出典がそろうこと、新しいこと、の順に見て選ぶ。

国を並べるときは、`sql` を `UNION ALL` でつなぐ。`areas` の項目の `sql` は `area` の列を持つので、一覧の国に絞ってそのままつなぐ。

```sql
SELECT 'US' AS area, year, value FROM (
  SELECT year(period_start) AS year, value
  FROM bls.time_series.observations
  WHERE series_id = 'LNU04000000' AND frequency = 'annual'
)
UNION ALL
SELECT 'EU', year, value FROM (
  SELECT year, value
  FROM eurostat.statistics.observations
  WHERE dataset_code = 'une_rt_a' AND series_key = 'A.Y15-74.PC_ACT.T.EU27_2020'
)
```

書くのは取り出し方だけで、値は写さない。SQL を毎日実行した結果は、Queria の
[indicators](https://queria.io/ja/datasets/queria/indicators) データセットにある。対応は人が確かめてここに書く。
配布元が公表している分類やコードの一覧は、ここに写さず、配布元のデータセットの表を使う。

## 名前の基準

- 一般のデータ（地図・施設・海外由来など）: schema.org の語を snake_case にする
- 日本の公的データ（自治体・国の統計や台帳）: GIF の英語名を snake_case にする。ただし GIF の
  語が schema.org の語に修飾を足しただけのとき（`latitudeOfRepresentativePoint`）は短い方を使う
- どの語彙にも無い項目は、複数のデータセットで使うときだけ語彙の欄を空にして足す
- 実体は、国の ISO 3166-1 alpha-2 コードを小文字にして `.` でつないだ名前にし（`jp.city`・`au.sa1`）、その国のファイルに書く。`world.yml` の実体だけ接頭辞を付けない

`lat` や `pref_code` のような既存の省略形は `aliases` に入れる。

## データセットからの使い方

[tabledoc](https://tabledoc.queria.io/ja/) のテーブルのファイルでは、列が持つ実体を `entity` に書く。

```yaml
columns:
  - name: postal_code
    entity: jp.postal_code
```

列名は、日本の公的データなら `data_elements.csv` の `name` に、一般のデータなら `schema_org` を snake_case にしたもの（空なら `name`）に揃える。`entity` は `entities/` の `name` に揃える。

次のツールがここから実体を読むので、新しい実体はまずここに足す。

- tabledoc は `entities/` から[識別子](https://tabledoc.queria.io/ja/spec/identifiers)の一覧を作る
- Queria は title と aliases で、何を識別する列があるかからテーブルを探す。また、ここにある実体を書いた列のデータセットを公開できる

## 語彙の出典

- schema.org: [schema.org](https://schema.org/)（CC BY-SA 3.0）
- ダブリンコア: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)
- ORG: [The Organization Ontology](https://www.w3.org/TR/vocab-org/)（W3C）
- Wikidata: [Wikidata](https://www.wikidata.org/)（CC0 1.0）
- GIF: [digital-go-jp/GIF](https://github.com/digital-go-jp/GIF)（デジタル庁）
- IMI: [共通語彙基盤 コア語彙 2.4.2](https://imi.go.jp/core/core242/)（CC0 1.0）

これらの語彙は Queria に公開データセット（`schemaorg`・`gif`・`imi`）として載っていて、SQL で引ける。

## 検査

```bash
uv run scripts/check.py
```

実体名の重複と国ごとのファイルの名前の付け方、実体に title・description・`url`・形があること、`kind` が `kinds.yml` にあり `level` が種類に合うこと、つながりの語が `relations.yml` にあり相手の実体が `entities/` にあること、データ項目の `entity` が `entities/` にあること、GIF・schema.org の語が実在すること、
`name` がそれらの snake_case であること、`aliases` が重複しないこと、指標の `sql` が 1 年に 1 行を返し、世界銀行の値との差が 5% 以内（単位が % の指標は 0.5 ポイント以内でもよい）であること、`entities` の `sql` が `id` と `date` の組で 1 行を返し、`id` の桁数か文字数が実体の形に合うことを確かめる。PR ごとに CI が回す。データセットは毎日更新されるので、毎日 1 回も同じ検査をし、失敗したら知らせる。

## ライセンス

[CC0 1.0](LICENSE)。

## 事実

`links/<実体>.yml` の 1 項目は、その実体についての 1 種類の事実を表す。ファイル名は `entities/` の実体の `name`。

- `name`: 事実の名前。同じ実体の中で重複しない
- `title`・`description`・`unit`: 日本語（`ja`）と英語（`en`）。`title` は実体を主語にした動詞の文、`unit` は行を数える単位
- `table`・`key`: 事実を持つテーブルと、実体を識別する列。この列にはその実体の `entity` が付いている
- `sql`: 事実を 1 行ずつ返す SELECT。`id` の列に実体の ID を返す
- `order`: 行を並べる順
- `amount`（任意）: 合計してよい金額や数量の列
- `caveats`（任意）: 集計するときの注意。日本語と英語
- `example`: 1 行以上を返す ID。上場企業や官公庁など、公共のものを使う

```yaml
- name: major_shareholders
  title: { ja: "株を持たれている", en: "Is held by major shareholders" }
  unit: { ja: "大株主", en: "shareholders" }
  table: edinet.filings.company_major_shareholders
  key: legal_entity_number
  order: shareholding_ratio DESC
  example: "1180301018771"
  sql: |
    SELECT legal_entity_number AS id, period_end, shareholder_name, shareholding_ratio
    FROM edinet.filings.company_major_shareholders
    QUALIFY dense_rank() OVER (PARTITION BY legal_entity_number ORDER BY period_end DESC) = 1
```

ある法人の事実は `SELECT * FROM (<sql>) WHERE id = '<法人番号>' ORDER BY <order>` で取り出す。

## 用途

`uses/<用途>.yml` は `name`、日本語と英語の `title`・`description`、入口になる実体（`entity`）、見る事実の並び（`links`）を持つ。`links` にはその実体の `links/` にある `name` を書く。
