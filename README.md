# vocabulary

[日本語](README.ja.md)

Shared names and meanings for the columns of open data, starting with Japan. If two datasets use different column names
for the same thing, this vocabulary links them. [tabledoc](https://github.com/queria-io/tabledoc) and Queria read it, and
other tools can too. Anyone can propose a change by pull request.

## Files

- `entities/<country>.yml`: what a column identifies (prefecture, municipality, grid square, corporation, ...), one file per
  country by its ISO 3166-1 alpha-2 code (`jp.yml`, `au.yml`). Columns that identify the same entity can be joined, even
  when their code formats (number of digits) differ. An entity goes on a code column that is a join key, not on a name column
- `entities/world.yml`: entities that belong to no single country, such as `country`, `disease` and `aquatic_species`
- `kinds.yml`: the kinds that all countries share, such as country, area and organization. Each entity names one as its `kind`
- `data_elements.csv`: what a column represents, and its standard name. These are data elements
  in the sense of ISO/IEC 11179
- `indicators/<indicator>.yml`: how to get the same statistic, such as population or unemployment, from each country's own
  tables, which differ in layout and unit, and which source to use for each municipality or company
- `identifiers.yml`: vocabulary of identifiers, such as corporate numbers and school codes, and how the IDs of entities are built from them
- `relations.yml`: how entities relate to each other, such as "a facility is in a municipality" or "a company has a parent": the name of each relation, the SQL that returns it, its source and its license
- `links/<entity>.yml`: facts about an entity. Each one ties the entity to a table, such as "a corporation files financial statements"
- `uses/<use>.yml`: the facts to read for one purpose, picked from `links/` and put in order
- `dataset/`: the dataset (`vocabulary` on Queria) that turns the files above into tables you can search with SQL. It is rebuilt on every merge to main. Edit the files above, not the tables

For example, the entity of `prefecture_code` is `jp.prefecture`. `prefecture` (the name) is a name column and has no entity.

## Columns of data_elements.csv

- `name`: the column name used in Japanese public data
- `title`: the Japanese label, from GIF, or IMI when GIF has none
- `schema_org`: the schema.org property
- `gif_class`, `gif_term`: the GIF class and English term. GIF URIs are provisional as of v2.4, so terms are referenced by the pair
- `imi_term`: the IMI core vocabulary term, under `http://imi.go.jp/ns/core/rdf#`
- `entity`: the entity this element identifies (a `name` in `entities/`), empty if it is not an identifier
- `type`, `format`: the type and the shape of values
- `aliases`: other column names for the same element, separated by `;`
- `note`: why a choice was made

## Entities

Each entity in `entities/<country>.yml` has:

- `name`: the name a column uses to say it holds this entity. It starts with the country code (ISO 3166-1 alpha-2, in lower case) and a dot, as in `jp.city` and `us.cik`. Only the entities in `world.yml`, such as `country` and `disease`, belong to no country and have no country code
- `former_names` (optional): earlier names. `jp.city` used to be `city`. Some columns may still use an earlier name, so treat it as the current one when you read them. Do not use it on new columns
- `kind`: the kind that all countries share, one `name` in `kinds.yml` (`country`, `area`, `organization`, `place`, `product`, `legislation`, `project`, `grid`, `postal_code` or `disease`)
- `level`: the rank of an area by size. The country is 0, the areas directly under it are 1, those under them are 2, and so on. Two ways of dividing the same area can have the same level (`jp.town` and `jp.small_area`). The same level in two countries does not mean a similar size or population
- `title`, `description`: in Japanese (`ja`) and English (`en`)
- `aliases`: other names for the entity, used to find it by search
- `url`: where the code system is defined
- `forms`: the shapes of its codes. A form has a `title` and one of `digits`, `letters` (for codes made of letters) or `pattern` (a regular expression that matches the whole value, for codes that mix letters and digits or vary in length). `starts_with` says that its first digits are a
  code of that many digits (the 6-digit `jp.city` code starts with the 5-digit one), so columns in different forms join on those digits
- `relations` (optional): how the entity relates to another one. A relation has `property`, the name of a relation in `relations.yml`, and
  `entity`, the entity it points to. It says only that the two are related. Join them with a table that holds both codes for
  the date you need, not by cutting the code, because mergers and reorganized wards change codes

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

The relations of the entities of Japan:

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

The `location` of a `jp.legal_entity` is its registered head office, not where it has shops or factories. `jp.mesh` has no relation
to `jp.city`, because a grid square can cross municipal borders.

```yaml
- name: jp.small_area
  relations:
    - { property: containedInPlace, entity: jp.city }
```

The two forms of `country` do not start with each other (`DK` and `DNK`), so join columns in different forms through a
table that holds both codes, such as `un_population.prospects.locations` on Queria:

```sql
SELECT p.name, l.country_code
FROM foursquare.places.world_places AS p
JOIN un_population.prospects.locations AS l ON l.iso2_code = p.country
```

Readers take Japan first, then the other files in the order of their names.

Always use a code together with the name of its entity. `jp.city` has 5-digit codes, and so do areas of other countries, so the value alone does not tell them apart.

## Identifiers and entity IDs

`identifiers.yml` lists the kinds of identifiers that public bodies and international organizations assign, such as corporate numbers and school codes.
The ID of an entity, such as a company or a station, is built from one of these identifiers instead of a newly assigned number.

- `name`: the name of the identifier. A national identifier starts with the country code and a dot, followed by its official name (`jp.legal_entity_number`). For Japan, the name is the same as the `name` in `data_elements.csv`. International identifiers have no country code (`lei`). Use the official name when there is one (`gers`), and otherwise the name of the service that issues it (`wikidata`)
- `former_names` (optional): earlier names
- `title`, `url`: the name in Japanese and English, and a page that describes the identifier
- `publisher`: the body that assigns it. One body can assign many kinds of identifiers, and its name or role can change, so it is not part of `name` or the ID
- `pattern`: a regular expression for the form used in IDs
- `entities` (optional): the entities it identifies (`name` in `entities/`)
- `entity_id`: whether it is used for IDs. It is `false` for identifiers that can belong to several things or move to another thing. Those are only used to look up other identifiers
- `same_as` (optional): its name in other lists: the Wikidata property (`wikidata`), the [org-id.guide](https://org-id.guide/) code (`org_id`) and the ISO 6523 number (`iso_6523`)
- `reuse`: whether the same value is given to another thing later. `never` (the assigning body rules it out), `none_found` (checked in public data, none found), `reused` (there is a known case), `unknown` (not checked)
- `history` (optional): how to get the history of the values
- `names` (optional): how to look up a name by value

### How IDs are written

An ID joins the name of the identifier and its value with `-`. Replace `.` and `_` in the name with `-`, and keep the value as it is written in the source.
Ignore case when looking up an ID.

- Tokyo Metropolis: `jp-local-government-code-130001`
- Tokyo Station: `jp-station-group-code-` and its 6-digit code
- Japan: `iso-3166-1-JP`
- Type 2 diabetes: `icd-10-E11`
- A Wikidata item: `wikidata-Q42`

The first part says which identifier it is. It is not the type of the entity. If the type changes, for example when a town becomes a city, the ID stays the same as long as the value does.

The 2-digit prefecture codes and 5-digit city codes are other ways of writing the local government code, so convert them to the 6 digits with the check digit. Convert 3-letter country codes to 2 letters.

### When an entity has two or more identifiers

- Use the one listed first in `identifiers.yml` among those with `entity_id: true`. The entity should also be found by the others
- Cities and prefectures have both a local government code and a corporate number. Use the local government code
- If an entity has two values of the same identifier, use the smaller one. For a hospital with separate codes for medical and dental care, that is the medical one
- For shops and facilities without a public identifier, use the Overture Maps ID, or else the Wikidata item ID. Use the Queria place ID only when there is neither

### When an entity has two or more types

One entity can have several types. They are not part of the ID. They follow from the identifiers the entity has:
take every identifier that points to the same thing, look at its `entities` in `identifiers.yml`, and collect the `kind` of each.
The `sql` of `sameAs` in `relations.yml` returns the pairs that point to the same thing.

- Tsukuba has a local government code, so it is an `area`. It also has a corporate number, so it is an `organization` too. Its only ID is the one with the local government code
- A ward of a designated city has a local government code but no corporate number, so it is only an area
- A university and the school corporation that runs it are different entities. The corporate number belongs to the corporation, so it adds no type to the university

Do not use the `sameAs` rows whose `subject` is `wikidata` to decide types. One Wikidata item can cover different things, such as a school and its corporation.

### Looking up names

The `sql` in `names` returns `id`, `name_ja` and `name_en`, one row per value. It includes values no longer in use, with their latest name.
If the source has only a Japanese or only an English name, the other is NULL. Translated names are not added. A value without a row does not exist or is not in the source.
`sample` limits the rows that the check looks at. Do not apply it when looking up names.

For example, the name of the municipality whose code is `082201`:

```sql
SELECT name_ja FROM (/* sql in names of jp.local_government_code */) WHERE id = '082201'
```

### History of identifiers

Keep the current list at one row per value, and the history in a separate table with one row per value and period. Limit its columns to the value, the name, the start date, the end date and the value that succeeded it.

The `sql` in `history` returns `id`, `name`, `valid_from` and `valid_to`. `dates` tells what the dates mean: `changed` is the date of the change given in the source, and `noticed` is the date a change was found by comparing the list with the previous one, or the fiscal year in which it was listed.
Do not use a `noticed` date as the date of the change.

The check fails when the same value is used under a different name after a period without use. A person then looks at it. If the same thing was only renamed, add the value to `same`.
If it was given to another thing, set `reuse` to `reused` and add the last year of use to the end of the ID of the earlier thing. The country code `CS` was used for Czechoslovakia and then given to Serbia and Montenegro in 2003, so Czechoslovakia becomes `iso-3166-1-CS-1993`.
Reuse without a gap looks the same as a change of name, so this check does not find it.

### Groups in statistics

Some items in statistics combine several things, such as "tunas" or "diabetes".

- If the identifier system has a value for the group itself and it covers the same things, use that value. The ICD-10 block for diabetes is `icd-10-E10-E14`
- Do not give an ID to a group that has no value or covers different things. Do not use the value of one member or a similar value instead. "Tunas" (まぐろ類) in the Japanese fishery statistics is not the same as `TUS` (True tunas NEI) in ASFIS, because the figures for `TUS` only cover the catch that is not identified by species
- Treat a group without an ID as an item of the statistics, and keep the values of its members in a column. `e_stat.code.icd10_disease_categories` has the ICD-10 codes covered by each disease category

## Relations

Each relation in `relations.yml` has:

- `name`: a term with the right meaning from schema.org, Dublin Core (`dcterms`) or the W3C [Organization Ontology](https://www.w3.org/TR/vocab-org/) (`org`), tried in that order. Only when none of them has one, the English label of the Wikidata property in lowerCamelCase
- `inverse` (optional): the name of the relation in the other direction
- `title`, `description`: in Japanese (`ja`) and English (`en`)
- `same_as`: terms with the same meaning: `schema_org`, `dcterms`, `org`, and the Wikidata property (`wikidata`, or `wikidata_inverse` for the other direction)
- `reason` (optional): why the name is not from schema.org. Required when no standard has the term
- `sources`: how to get the relation. When two sources cover the same kinds of ends, the first one is authoritative, and later ones fill in what it lacks
  - `subject`, `objects`: the two ends, as the `name` of an entity in `entities/`. Facilities, stations and other things whose `jp.school`, `jp.station` or `jp.medical_institution` ID is not known are written as `wikidata`, and their ID is the Wikidata item ID (`Q` and a number)
  - `dataset`: the Queria dataset that holds the original data
  - `license`: the terms of the original data, as one of the license IDs of `dataset`
  - `source`, `note`: same as in the `sources` of an indicator
  - `sql`: a query that returns the relations still in force, one row each

The query returns these columns:

- `subject_id`, `object`, `object_id`: the ID of the subject, the entity name of the other end, and its ID. One row per combination
- `valid_from`: the day the relation began. For `isReplacedBy`, the day it was replaced. NULL when unknown
- `as_of`: the date of the document that states the relation. NULL when unknown
- `source_url`: the page that states the relation, or the publisher's page when there is no page for each relation

The source and the license are written once per entry in `sources`, not on every row. When you combine sources, keep track of which one each row came from:

```sql
-- Corporations that operate hospitals, stations and so on, with the source and the license
SELECT r.*, 'operator' AS relation, 'Wikidata' AS source, 'CC0-1.0' AS license
FROM (/* the sql of operator in relations.yml */) AS r
WHERE r.object = 'jp.legal_entity'
```

Classifications such as industries and stock markets, and ties to individuals such as founders and representatives, are not relations here.

## Indicators

Each file in `indicators/` holds one indicator:

- `name`: the name of the indicator, same as the file name
- `title`, `description`, `unit`: in Japanese (`ja`) and English (`en`). `unit` is the unit of the values the SQL returns
- `aliases` (optional): other names for the indicator ("wage", "salary"), used to find it by search. An alias must not be a `title` or an alias of another indicator
- `same_as` (optional): the ID of the same indicator in other lists. `worldbank` is World Development Indicators and
  `data_commons` is a Data Commons StatisticalVariable
- `sources`: how to get it for each area
  - `area`: the country or area, as an upper-case ISO 3166-1 alpha-2 code. The European Union is `EU`
  - `areas`: a list of countries, written instead of `area` when one query gets many countries under the same definition, as from the tables of an international organization. The `sql` returns `area` (the country code), `year` and `value`, and only the rows of the listed countries are used
  - `sql`: a query that returns `year` and `value`, one row per year. It reads the national statistics office's tables from
    public datasets on Queria. When there is none, it reads an international organization such as the OECD and says so in `note`
  - `source`: what to cite. `title` is the publisher and the statistic, and `url` is its page on the publisher's website
  - `note`: where the definition differs from other areas, such as the reference date or the ages covered
  - `comparable` (optional): `false` when the definition differs too much to be shown on the same chart as other areas
- `entities`: how to get it for each entity of one kind, such as every country, municipality or company. Each entity has one source chosen as the default
  - `entity`: the `name` of an entity in `entities/`
  - `sql`: a query that returns `id` (the entity's ID), `date` (the reference date or the end of the fiscal period) and `value`, one row per `id` and `date`
  - `source`, `note`: same as in `sources`
  - `reason`: why this source is the default
  - `others` (optional): other sources of the same indicator. Each has `source` and `sql`, and `difference` says why its values differ
    - `kind`: why the values differ. `definition` (a different population or scope is counted), `estimate` (values calculated for years or areas without published figures), or `revision` (the same statistic before a correction or revision)
    - `usual_difference`: the usual range of the relative difference from the main source, as [lower, upper]. `[-0.03, 0.08]` means from 3% below to 8% above the main value. `scripts/check.py` checks that 90% of the entities fall within the range, and that the value for the median entity is between one fifth and five times the main value, so a change of unit is caught even where the range is wide. This catches misread sources and unit changes, not the circumstances of individual areas

A file needs `sources`, `entities` or both. To choose the default source, check in this order that it fits the definition of the indicator, covers every entity, adds up to the figures of larger areas, matches the source of the indicators shown with it, and is recent.

To put countries side by side, join the queries with `UNION ALL`. The `sql` of an entry with `areas` already returns the `area` column, so filter it to the listed countries and join it as it is:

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

The files hold queries, not values. The [indicators](https://queria.io/datasets/queria/indicators) dataset runs them every day and
keeps the results in one table. The mapping itself is written by hand here. Classifications
and code lists that a publisher does provide stay in that publisher's dataset and are not copied here.

## Naming

- General data (maps, places, data from outside Japan): schema.org terms in snake_case
- Japanese public data (national and local statistics and registers): GIF English terms in snake_case,
  except where the GIF term only qualifies a schema.org term (`latitudeOfRepresentativePoint`), in which case the shorter one wins
- Elements found in no vocabulary are added with the vocabulary columns left empty, and only when more than one dataset uses them
- Entities start with the ISO 3166-1 alpha-2 code of their country in lower case and a dot (`jp.city`, `au.sa1`) and go in that country's file. Only those in `world.yml` have no prefix

Existing abbreviations such as `lat` or `pref_code` go in `aliases`.

## Using it in a dataset

In a [tabledoc](https://tabledoc.queria.io/) table file, a column says which entity it holds with `entity`:

```yaml
columns:
  - name: postal_code
    entity: jp.postal_code
```

The column name follows `name` in `data_elements.csv` for Japanese public data, and the `schema_org` term in snake_case for general data (`name` when it is empty). `entity` follows `name` in `entities/`.

These read the entities from here, so add a new entity here first:

- tabledoc builds its list of [identifiers](https://tabledoc.queria.io/spec/identifiers) from `entities/`
- Queria uses the titles and aliases to find tables by what they identify, and accepts a dataset whose columns name these entities

## Sources

- schema.org: [schema.org](https://schema.org/) (CC BY-SA 3.0)
- Dublin Core: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)
- ORG: [The Organization Ontology](https://www.w3.org/TR/vocab-org/) (W3C)
- Wikidata: [Wikidata](https://www.wikidata.org/) (CC0 1.0)
- GIF: [digital-go-jp/GIF](https://github.com/digital-go-jp/GIF) (Digital Agency)
- IMI: [Infrastructure for Multilayer Interoperability core vocabulary 2.4.2](https://imi.go.jp/core/core242/) (CC0 1.0)

These vocabularies are published on Queria as datasets (`schemaorg`, `gif`, `imi`) and can be queried with SQL.

## Checks

```bash
uv run scripts/check.py
```

Checks that entity names are unique and follow their country's file, that each entity has its titles, descriptions, `url` and
forms, that each `kind` is in `kinds.yml` with a `level` that fits it, that each relation is in `relations.yml` and points to an existing entity, that every `entity` in `data_elements.csv` exists in `entities/`, that
the GIF and schema.org terms exist, that `name` is their snake_case form, that `aliases` do not collide, and that the SQL of each indicator returns one row per year and stays within 5% of the World Bank value, or within 0.5 points when the unit is %, and that the SQL under `entities` returns one row per `id` and `date` with IDs in one of the entity's forms. CI runs it on every pull request, and once a day because the datasets are updated daily.

## License

[CC0 1.0](LICENSE).

## Facts

Each item in `links/<entity>.yml` is one kind of fact about that entity. The file name is the `name` of an entity in `entities/`.

- `name`: the name of the fact, unique within the entity
- `title`, `description`, `unit`: Japanese (`ja`) and English (`en`). `title` is a verb phrase with the entity as its subject, and `unit` is what one row counts
- `table`, `key`: the table that holds the fact and the column that identifies the entity. That column carries the entity in its `entity` declaration
- `sql`: a SELECT that returns one row per fact, with the entity's ID in the `id` column
- `order`: how to sort the rows
- `amount` (optional): a column of money or quantity that can be summed
- `caveats` (optional): what to watch for when aggregating, in Japanese and English
- `example`: an ID that returns at least one row. Use a public body such as a listed company or a government office

To read the facts about one corporation, run `SELECT * FROM (<sql>) WHERE id = '<corporate number>' ORDER BY <order>`.

## Uses

`uses/<use>.yml` has a `name`, a `title` and `description` in Japanese and English, the entity to start from (`entity`), and the facts to read in order (`links`). Each entry of `links` is a `name` in that entity's `links/` file.
