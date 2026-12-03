# Kizzy Terra — Personal Website (`kterra.github.io`)

Personal academic and technical researcher website built with an explicit Python 3 static site generator (zero external dependencies), modeled after [hallpaz.github.io](https://hallpaz.github.io/).

## Project Structure

```text
kterra.github.io/
├── build.py                  # Static site generator (reads data/ & content/ -> writes docs/)
├── data/
│   ├── site.json             # Identity, bio, research interests, links, navigation
│   ├── publications.json     # Preprints, journal articles, chapters, thesis + BibTeX
│   ├── teaching.json         # Courses, workshops, MBA & undergraduate teaching
│   ├── media.json            # Interviews, policy panels, press mentions, podcasts
│   └── news.json             # Chronological timeline updates
├── content/
│   └── blog/                 # Markdown blog posts with YAML-style frontmatter
├── static/
│   ├── css/style.css         # Design system (dark default + warm light theme)
│   ├── js/main.js            # Theme toggle, mobile nav menu, BibTeX drawer & copy
│   ├── img/avatar.svg        # Portrait placeholder (replace with profile.jpg/webp)
│   └── files/CV_Kizzy_Terra.pdf
└── docs/                     # Generated output for GitHub Pages (/docs source)
```

## Quick Start

1. **Rebuild the site** after editing any file in `data/`, `content/`, or `static/`:
   ```bash
   python3 build.py
   ```

2. **Preview locally**:
   ```bash
   python3 -m http.server -d docs 8000
   ```
   Open [http://localhost:8000](http://localhost:8000) in your browser.

## Easy Customizations

- **Add your portrait photo:** Place your photo at `static/img/profile.jpg` (4:5 aspect ratio recommended) and update `"avatar"` in `data/site.json` from `"/static/img/avatar.svg"` to `"/static/img/profile.jpg"`, then run `python3 build.py`.
- **Add your arXiv link:** Once published, add the `arxiv.org/abs/...` URL to the `"paper"` link in `data/publications.json`, then run `python3 build.py`.
- **Write a new blog post:** Create a `.md` file in `content/blog/` using the existing post as a template, then run `python3 build.py`.
- **Change accent color:** Edit `--accent` inside `static/css/style.css`.

## Deploy to GitHub Pages

1. Create a repository named `kterra.github.io` on GitHub and push this directory.
2. In **Settings → Pages**, set **Source** to **Deploy from a branch**, branch `main` (or `master`), folder **`/docs`**.
3. Your site will go live at `https://kterra.github.io/`.
