{% if execute %}
    {% set missing = run_query(
        "select rarity, code_suggere, niveau_suggere, regle_niveau from "
        ~ ref('int_rarity_unmapped') ~ " order by rarity"
    ) %}
    {% for row in missing.rows %}
        {% set name = row[0] %}
        {% set csv_name = '"' ~ (name | replace('"', '""')) ~ '"' if modules.re.search('[,"\r\n]', name) else name %}
        {% set code = row[1] or modules.re.sub('[^a-z0-9]+', '_', name | lower).strip('_') %}
        {% set level = '' if row[2] is none else row[2] | string %}
        {{ log(
            "Rareté absente du seed rarity_levels : "
            ~ (name | tojson)
            ~ " ; ligne CSV proposée : "
            ~ (csv_name ~ "," ~ code ~ "," ~ level) | replace("\n", " ") | replace("\r", " ")
            ~ " (niveau : " ~ row[3] ~ ")",
            info=true
        ) }}
    {% endfor %}
{% endif %}

select rarity
from {{ ref('int_rarity_unmapped') }}
