"""Replace {{ release }} in the pages with extra.release from mkdocs.yml."""


def on_page_markdown(markdown, *, config, **kwargs):
    return markdown.replace("{{ release }}", config["extra"]["release"])
