# Knowledge Panel Toolkit

A DIY playbook and monitoring tool for getting Google to recognize *you* as an entity in its Knowledge Graph — the thing that triggers a **Knowledge Panel** (the info card on the right of search results) and feeds AI answers in ChatGPT, Gemini, and Perplexity.

Agencies charge $5,000–8,000 for this. The method is not secret. This repo gives you the playbook and a script to measure your progress.

## The core idea

You cannot pay Google for a Knowledge Panel. It appears when Google is *confident* it understands you as a distinct, well-cited entity. So the whole game is feeding that confidence: a clear home page, structured data, consistent profiles, a Wikidata entry, and authoritative references — all pointing at the same identity.

## The method (four phases)

**1. Assess.** Baseline what Google currently knows about you. Run `kg_monitor.py` (below) to check whether an entity exists for your name and its confidence score.

**2. Shape.** Build an "entity home" — a page you control (your site's About page) with `Person` JSON-LD schema. Use the template in [`schema/person.jsonld`](schema/person.jsonld). The critical field is `sameAs`: list every profile that is you. Keep your name, role, and headshot identical everywhere.

**3. Trigger.** Add the signals you're missing:
   - **Wikidata entry** — the single strongest lever, and a lower bar than Wikipedia. Create a well-referenced item (occupation, employer, education, official website, external IDs, described-at-URLs). Every statement needs a real source.
   - **Profile network** — claim/complete ~15–20 authoritative profiles (LinkedIn, Crunchbase, Muck Rack, Gravatar, about.me, industry directories), each linking back to your home and listed in your `sameAs`.
   - **Citations** — a few independent references (press, bylines, speaker pages, podcasts) tying your name to what you do.

**4. Maintain.** Run `kg_monitor.py` weekly. When the entity strengthens and a panel appears, claim it via Google (verified through your site or a linked profile), then keep it accurate.

## Usage

```bash
# 1. Enable "Knowledge Graph Search API" on a Google Cloud project, create an API key
export GOOGLE_KG_API_KEY="AIza..."

# 2. Baseline
python3 kg_monitor.py --name "Your Name" --baseline

# 3. Re-run weekly to watch your result_score climb
python3 kg_monitor.py --name "Your Name"
```

The script reports whether Google recognizes an entity for the name, its KGMID, and a `resultScore` you can track over time. A recognized entity is the precondition for a Knowledge Panel.

## Realistic timeline

With strong existing signals, a minimal "mini" panel can appear in a few weeks; a fuller panel in roughly 2–3 months. Contested/common names take longer. None of it is guaranteed — Google decides.

## What this repo will not do

No fake profiles, no fabricated facts, no gaming. This only structures *true, public* information so machine systems can reconcile it. That is also what keeps a Wikidata entry from being deleted.

## License

MIT — see [LICENSE](LICENSE).

---

Built by [Cemre Akkaya](https://cemreakkaya.com).
