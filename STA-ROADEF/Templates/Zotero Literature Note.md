---
title: "{{title | replace('"', '\\"')}}"
authors:
{%- for creator in creators %}
  - "{{creator.firstName}} {{creator.lastName}}"
{%- endfor %}
year: {% if date %}{{date | format("YYYY")}}{% endif %}
citekey: "{{citekey}}"
type: "{{itemType}}"
publication: "{{publicationTitle | replace('"', '\\"')}}"
doi: "{{DOI}}"
url: "{{url}}"
tags:
  - literature-note
{%- for tag in allTags %}
  - "{{tag.tag | replace(' ', '-')}}"
{%- endfor %}
status: "to-read"
created: {{importDate | format("YYYY-MM-DD")}}
---

# {{title}}

> [!info] Métadonnées
> - **Auteurs :** {{authors}}
> - **Année :** {% if date %}{{date | format("YYYY")}}{% else %}N/A{% endif %}
> - **Publication :** {{publicationTitle}}
> - **Clé de citation :** `{{citekey}}`
> - **Liens :** [Ouvrir dans Zotero]({{desktopURI}}){% if pdfZoteroLink %} | {{pdfZoteroLink}}{% endif %}{% if DOI %} | [DOI](https://doi.org/{{DOI}}){% endif %}{% if url %} | [Lien web]({{url}}){% endif %}

{% if abstractNote %}
## Résumé (Abstract)
{{abstractNote}}
{% endif %}

## Notes de lecture
- **Problème étudié :** 
- **Méthode / Modélisation :** 
- **Résultats principaux :** 
- **Limites / Remarques :** 
- **Lien avec mon sujet :** 

---

## Annotations & Surlignages Zotero
{% persist "annotations" %}
{%- for annotation in annotations %}
{%- if annotation.annotatedText %}
> {{annotation.annotatedText}} ([p. {{annotation.pageLabel}}]({{annotation.desktopURI}}))
{%- endif %}
{%- if annotation.imageRelativePath %}
![[{{annotation.imageRelativePath}}]] ([p. {{annotation.pageLabel}}]({{annotation.desktopURI}}))
{%- endif %}
{%- if annotation.comment %}
- **Commentaire :** {{annotation.comment}}
{%- endif %}

{% endfor -%}
{% endpersist %}
