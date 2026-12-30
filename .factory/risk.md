# Change risk

How risky a change to `bmorri13/daily_news_app` is, and so how much of a person's attention it gets. Written for dependency updates first. A triage agent reads this file; the owner owns it.

A merge to `master` deploys: the `Build and Deploy` workflow builds the images on the server and replaces the running containers. The deploy then asks the site for its page and for something out of the database, and fails when it gets no answer. The agent merges what a low rule marks `rollback`, once every check in its own code passes, and undoes it itself when the deploy or the site then fails. A person merges everything else.

## Tiers

| Risk | What it looks like here | Agent does | Person does |
|---|---|---|---|
| Low | Patches of any package, minors of the packages that neither draw the page nor carry the API, and rebuilds or patches of the base images. The `Checks` workflow builds the same images on the pull request, runs the daily job in them, and opens the site in a browser. | Checks the change against the release notes and this file, merges it, checks the deploy and the live site, and puts the previous versions back if that failed | Nothing, unless the agent finds a reason to ask |
| Medium | Minors of what draws the page (Next.js, React, Tailwind) and of what serves the API, calls Claude or talks to the database, minors of the base images, and a refresh of the whole lock file. Several of the Python packages are below 1.0, where a minor can break things. | Reads the release notes, checks the code against the new version, and comments what to watch | Reviews, merges, then looks at the site |
| High | Any other major, and anything that changes a workflow: the deploy holds the credentials for the server, the database and Claude. | Writes up what breaks and the steps to roll it out by hand. Never recommends merging unread | Reviews, merges and does the rollout |

## Rules

A change gets the highest tier of every rule that matches it. A change no rule matches is **medium**. The agent may raise a tier when it finds a reason to, never lower one. `Path` is a glob over the files the change touches, `Package` a glob over the package name, `Update` is `*` or a list of `digest`, `patch`, `minor`, `major`, `lock`. `Agent` is `comment`, `merge` or `rollback`: `merge` lets the agent merge what a low rule matches, `rollback` lets it merge the revert as well when the update then fails its checks.

| Tier | Path | Package | Update | Why | Agent | Only while | After merge |
|---|---|---|---|---|---|---|---|
| high | `.github/workflows/**` | `*` | * | The deploy workflow holds the credentials for the server, the database and Claude, and nothing runs a changed deploy before the merge. | comment | | |
| high | `backend/**, frontend/**` | `*` | major | A major can need changes to the code or the configuration. | comment | | |
| medium | `frontend/package.json, frontend/package-lock.json` | `next, react, react-dom, tailwindcss` | minor | These draw the page. The checks show that the pages open and hold the right text, not that they look the same. | comment | | |
| medium | `backend/requirements*.txt` | `fastapi, starlette, uvicorn, pydantic, pydantic-settings, sqlalchemy, alembic, psycopg2-binary, apscheduler, anthropic, httpx, httpx2` | minor | These serve the API, call Claude and talk to the database. The checks use a stand-in for Claude and an empty database, so they do not show what the real ones answer. | comment | | |
| medium | `backend/Dockerfile, frontend/Dockerfile` | `*` | minor | A new Python minor can lack ready-made packages, and drops old parts of the standard library. | comment | | |
| medium | `frontend/package-lock.json` | `*` | lock | A refresh moves many packages without naming them. | comment | | |
| low | `backend/requirements*.txt, frontend/package.json, frontend/package-lock.json` | `*` | patch, minor | The `Checks` workflow builds the images, runs the daily job from the feeds to the API with the real libraries, and opens the digest and the newsletter in a browser. A revert deploys the previous versions. | rollback | | `Build and Deploy` / `deploy`; probe http https://news.bmosan.com/api/stats |
| low | `backend/Dockerfile, frontend/Dockerfile` | `*` | digest, patch | The same Python or Node.js version, rebuilt or patched. The `Checks` workflow builds and runs the images. | rollback | | `Build and Deploy` / `deploy`; probe http https://news.bmosan.com/api/stats |

## Checks

What can show that an update to each component is safe: what runs before the merge, what to look at after it to say the component came back, and how to back out. A gap is the reason a component cannot yet earn a lower tier. Written by hand: discovery does not recognise a deploy over SSH, so `refresh` would overwrite the last three columns.

| Component | Before merge | After merge | Back out | Gaps |
|---|---|---|---|---|
| `backend` | Workflow: Checks | The `Build and Deploy` workflow passes on the merge commit: it asks the site for the page and for `/api/stats`<br>Answers: `news.bmosan.com`<br>The next daily job (12:00 UTC) logs `job_completed` | Revert the merge: the deploy builds the previous versions | the daily job runs once a day, so a break in it that the stand-ins do not show is seen up to a day later; `requirements.txt` does not pin indirect packages, so each build may pick up newer ones |
| `frontend` | Workflow: Checks | The `Build and Deploy` workflow passes on the merge commit<br>Answers: `news.bmosan.com` | Revert the merge: the deploy builds the previous versions | nothing compares how the page looks |
| `.github/workflows` | None | The `Build and Deploy` workflow passes on the merge commit | Revert the merge | nothing runs a changed deploy before the merge |
| `docker-compose.prod.yml` | Workflow: Checks | The `Build and Deploy` workflow passes on the merge commit<br>Answers: `news.bmosan.com` | Revert the merge | the checks leave the tunnel out, and it runs `cloudflared:latest`: every deploy may bring a new one |
