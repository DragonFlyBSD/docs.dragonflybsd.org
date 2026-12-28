# About this documentation

This documentation is still in its early stages.

## How to contribute

1. Install MkDocs and the Material theme. On DragonFly BSD, as `root`:

    ```sh
    pkg install py312-mkdocs py312-mkdocs-material
    ```

    The `py312` prefix changes when the default Python version does. If the
    packages are not found, run `pkg search mkdocs-material` to see the current
    name.

2. Fork the [git repository](https://github.com/DragonFlyBSD/docs.dragonflybsd.org)
   and clone your fork, replacing `yourgithubuser` with your user name:

    ```sh
    git clone https://github.com/yourgithubuser/docs.dragonflybsd.org
    cd docs.dragonflybsd.org
    ```

3. Create a branch for your change:

    ```sh
    git checkout -b contribution
    ```

4. Start the MkDocs built-in server to preview the site while you edit:

    ```sh
    mkdocs serve
    ```

    Open <http://127.0.0.1:8000/> in a browser. The page reloads when you save a
    file. The pages are the Markdown files under `docs`.

5. Before committing, check that the site builds without warnings:

    ```sh
    mkdocs build --strict
    ```

6. Commit your change and push the branch to your fork. For example, if you
   edited this page:

    ```sh
    git add docs/about.md
    git commit -m "about: describe the change"
    git push origin contribution
    ```

7. Open a [pull request](https://github.com/DragonFlyBSD/docs.dragonflybsd.org/pulls)
   on GitHub.

## Explaining a term

Terms in `includes/glossary.md` get an explanation when the reader hovers over
them, on every page. To add one, add a line to that file.

## Updating the release version

Pages do not spell out the current release number. They use a placeholder that
the build fills in with the value of `release`, under `extra` in `mkdocs.yml`
(see `hooks/release.py`). For a new release, change only that value.
