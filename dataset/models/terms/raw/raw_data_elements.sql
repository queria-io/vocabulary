{# data_elements.csv の 1 項目を 1 行に読む。中身は JSON のまま #}

select * from read_json('data/data_elements.jsonl', format = 'newline_delimited', columns = {position: 'INTEGER', item: 'JSON'})
