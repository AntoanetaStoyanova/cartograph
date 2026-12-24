{% macro price_band(column_name) -%}
    case
        when {{ column_name }} > 0
            then round(exp(round(ln({{ column_name }}) / ln(1.05)) * ln(1.05)), 2)::decimal(12, 2)
    end
{%- endmacro %}
