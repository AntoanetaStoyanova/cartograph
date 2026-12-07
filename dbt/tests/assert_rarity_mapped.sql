{% if execute %}
    {% set missing = run_query("select rarity from " ~ ref('int_rarity_unmapped') ~ " order by rarity") %}
    {% for row in missing.rows %}
        {% set name = row[0] %}
        {% set csv_name = '"' ~ (name | replace('"', '""')) ~ '"' if modules.re.search('[,"\r\n]', name) else name %}
        {% set code = modules.re.sub('[^a-z0-9]+', '_', name | lower).strip('_') %}
        {{ log(
            "Rareté absente du seed rarity_levels : "
            ~ (name | tojson)
            ~ " ; ligne CSV proposée : "
            ~ (csv_name ~ "," ~ code ~ ",") | replace("\n", " ") | replace("\r", " "),
            info=true
        ) }}
    {% endfor %}
{% endif %}

select rarity
from {{ ref('int_rarity_unmapped') }}
