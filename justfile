# List the available build commands.
default:
    @just --list

# Check Quarto and its rendering dependencies.
check:
    python3 scripts/build.py check

# Render a lecture PDF and HTML slides; defaults to Lecture 01 in English.
render name="01-decentralized-systems" lang="en":
    python3 scripts/build.py lecture {{quote(name)}} --lang {{quote(lang)}}
    python3 scripts/build.py slides {{quote(name)}} --lang {{quote(lang)}}
    @{{quote(just_executable())}} pages-sync

# Build the complete student book PDF.
book lang="en":
    python3 scripts/build.py book --lang {{quote(lang)}}

# Build one lecture PDF, e.g. just lecture 01-decentralized-systems.
lecture name lang="en":
    python3 scripts/build.py lecture {{quote(name)}} --lang {{quote(lang)}}
    @{{quote(just_executable())}} pages-sync

# Build one standalone HTML slide deck.
slides name lang="en":
    python3 scripts/build.py slides {{quote(name)}} --lang {{quote(lang)}}
    @{{quote(just_executable())}} pages-sync

# Open a built slide deck in the default browser (use hr for Croatian).
preview name="01-decentralized-systems" lang="en":
    #!/usr/bin/env bash
    set -eu
    preview_name={{quote(name)}}
    preview_lang={{quote(lang)}}
    case "$preview_lang" in
        en) preview_root="output/slides" ;;
        hr) preview_root="output/hr/slides" ;;
        *) echo "Language must be en or hr." >&2; exit 1 ;;
    esac
    preview_file="$preview_root/$preview_name.html"
    if [ ! -f "$preview_file" ]; then
        echo "Slide deck not found. Build it with: just slides $preview_name $preview_lang" >&2
        exit 1
    fi
    open "$preview_file"

# Build every numbered lecture, every slide deck, and the complete book.
all lang="en":
    python3 scripts/build.py all --lang {{quote(lang)}}
    @{{quote(just_executable())}} pages-sync

# Build all materials and check the generated PDFs and slide decks.
test: all
    python3 scripts/verify_builds.py
    python3 scripts/check_attendance_qr.py

# Compare English and Croatian slide structure, timing, reveals and references.
language-check name="01-decentralized-systems":
    python3 scripts/verify_slide_languages.py {{quote(name)}}

# Check a built deck in headless Chrome; use all to check every deck.
browser-check name="01-decentralized-systems" lang="en":
    {{quote(env("COURSE_QA_PYTHON", ".tools/qa-venv/bin/python"))}} scripts/verify_slides_browser.py {{quote(name)}} --lang {{quote(lang)}}

# Preview a built deck, or render an SVG to its PDF derivative and a QA screenshot.
headless-preview target="01-decentralized-systems" lang="en":
    {{quote(env("COURSE_QA_PYTHON", ".tools/qa-venv/bin/python"))}} scripts/headless_preview.py {{quote(target)}} --lang {{quote(lang)}}

# Download a direct HTTPS image into project assets; never overwrite an existing file.
download-image url destination:
    python3 scripts/download_image.py {{quote(url)}} {{quote(destination)}}

# Install the Playwright-matched headless shell into the project.
browser-install:
    PLAYWRIGHT_BROWSERS_PATH="{{justfile_directory()}}/.tools/playwright-browsers" {{quote(env("COURSE_QA_PYTHON", ".tools/qa-venv/bin/python"))}} -m playwright install chromium --only-shell

# Stage the GitHub Pages site into output/site/ as the Pages workflow does and open its index.
pages-preview: pages-stage
    open "$PWD/output/site/index.html"

# Refresh output/site/ after a build, but only if it already exists; a failed check warns, never fails the build.
# Builds call this so the local site copy cannot go stale (lecturer, 2026-12-02).
pages-sync:
    #!/usr/bin/env bash
    if [ -d output/site ]; then
        {{quote(just_executable())}} pages-stage > /dev/null && echo "output/site/ osvježen." || echo "Upozorenje: output/site/ nije osvježen (vidi: just pages-stage)." >&2
    fi

# Stage the GitHub Pages site into output/site/ as the Pages workflow does, without opening it.
pages-stage:
    #!/usr/bin/env bash
    set -eu
    python3 scripts/check_attendance_qr.py
    rm -rf output/site
    mkdir -p output/site/pdf
    for f in output/hr/slides/*.html; do
        name=$(basename "$f" .html)
        jq -e '.status != "planned"' "lectures/$name/lecture.json" > /dev/null || continue
        cp "$f" "output/site/$name.html"
        cp "$f" "output/site/${name%%-*}.html"
        if [ -f "output/hr/lectures/$name.pdf" ]; then cp "output/hr/lectures/$name.pdf" output/site/pdf/; fi
    done
    cp assets/shared/fipu-logo.svg output/site/
    python3 scripts/build_pages_index.py output/site
