# Cards for Humanity

An icebreaker party game in the spirit of Cards Against Humanity, except AI paints the consequences.

Play a round of black cards with your team, type in each winning answer, and at the end the app stitches every answer into a mad-lib story set in 2046… then generates a gloriously unhinged sci-fi illustration of it.

## How it works

1. **Deal the cards.** The app shows one black card at a time from [`questions.md`](questions.md). Play each prompt out loud however you like — shout answers, vote, whatever your group does.
2. **Record the winner.** Type the winning answer (and optionally who played it) and move to the next card. The blank on the card fills in live as you type.
3. **Read the story.** When the deck runs out, the winning answers drop into the mad-lib template in [`madlib.md`](madlib.md), producing one collective, canonical account of the year 2046.
4. **Behold the masterpiece.** The finished story is sent to an image model (via OpenRouter), which renders a cinematic, deadpan-absurd illustration of whatever your group just invented. Images are saved to `images/`.

Progress is kept in the browser's localStorage, so an accidental refresh won't eat your round. Use **Back** to fix an answer or **Restart** to deal a fresh game.

## Quick start

You need an [OpenRouter](https://openrouter.ai/) API key for the image generation. Put it in a `.env` file next to `server.py`:

```
OPENROUTER_API_KEY=sk-or-...
```

Then run it either way:

```bash
docker compose up --build   # or simply:
python3 server.py           # no dependencies beyond the standard library
```

Open <http://localhost:8888> and start dealing.

## Make it yours

The whole game is two Markdown files — edit them and refresh (no rebuild needed, even in Docker; they're mounted as volumes):

- **`questions.md`** — one black card per bullet, shown in order. Use `____` for the blank. Question *N* fills slot `{{N}}` in the mad-lib.
- **`madlib.md`** — the final story template. Drop answers in with `{{1}}`, `{{2}}`, … and style it with Markdown.

Tweak the art direction in the `STYLE` prompt at the top of [`server.py`](server.py).

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `OPENROUTER_API_KEY` | *(required)* | OpenRouter key for image generation |
| `IMAGE_MODEL` | `google/gemini-3.1-flash-image` | Any OpenRouter image model |
| `PORT` | `8888` | Server port |
| `HOST` | `127.0.0.1` | Bind address |

## Under the hood

No frameworks, no build step, no dependencies:

- `server.py` — a tiny Python standard-library server that serves the static page and proxies one endpoint, `POST /api/image`, to OpenRouter (keeping your API key off the client).
- `index.html` — a single page of vanilla HTML/CSS/JS that runs the entire game.
- `Dockerfile` / `docker-compose.yml` — optional containerized setup; generated images still land in your local `images/` folder.
