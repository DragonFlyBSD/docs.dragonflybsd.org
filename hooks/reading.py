"""Show the reading time under the title and the last change at the end."""

import re
import subprocess

WORDS_PER_MINUTE = 200


def last_change(path, cwd):
    """Date of the last commit to a file, or "" without git or a history."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cd", "--date=format:%d %B %Y",
             "--", path],
            cwd=cwd, capture_output=True, text=True).stdout
    except OSError:
        return ""
    return out.strip().lstrip("0")


def on_page_markdown(markdown, *, page, config, **kwargs):
    date = last_change(page.file.abs_src_path, config["docs_dir"])
    if date:
        # The theme shows this value at the end of the page.
        page.meta["git_revision_date_localized"] = date

    if page.is_homepage or not markdown.startswith("# "):
        return markdown
    minutes = round(len(re.findall(r"\w+", markdown)) / WORDS_PER_MINUTE)
    if minutes < 2:
        return markdown
    title, _, body = markdown.partition("\n")
    return (f"{title}\n\n:material-clock-outline: {minutes} min read"
            f"\n{{ .reading-time }}\n{body}")


def on_page_content(html, **kwargs):
    # No link previews on the anchors of the headings, only on real links.
    return re.sub(r'(<a class="headerlink"[^>]*?) data-preview(="[^"]*")?',
                  r"\1", html)
