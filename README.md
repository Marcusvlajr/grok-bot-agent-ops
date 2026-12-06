# Grok Bot Agent Ops

I run my digital business as a team of 7 AI agents on [Grok Bot](https://grok.com/). This repo is a sanitized, public snapshot of how that team is organized: roles, the daily content pipeline, the verification rules, and the scripts that turn repeated checks into something an agent does not have to redo by hand.

I am [Marcus Junior](https://x.com/themarcusjr) (`@themarcusjr`), a builder from Brazil, learning AI automation in public. The goal is to become a reference for agent-based automation in Portuguese, by shipping real systems and teaching what I actually run.

Nothing in this repo posts, pays, or deletes anything. Agents prepare drafts. I approve.

## Architecture

The CEO agent is the only entry point. It routes work and checks it. It does not do the specialist's job, even when that would be faster. I am the only one who publishes, pays, or talks to the outside world.

```mermaid
flowchart TD
    MJ["MJ — human in the loop<br/>approve, post, payments"]
    CEO["CEO — Chief of Staff / CHECKER<br/>no proof, no pass"]
    Xpert["Xpert<br/>X content"]
    VD["VideoDirector<br/>short-form video"]
    MEI["MEIAdvisor<br/>affiliate funnel"]
    NT["NutevoTraffic<br/>organic traffic"]
    P3["Print3D<br/>3D printing"]
    MJ1["MJ1<br/>general assistant"]

    MJ -->|request| CEO
    CEO --> Xpert
    CEO --> VD
    CEO --> MEI
    CEO --> NT
    CEO --> P3
    CEO --> MJ1
    Xpert -->|draft + proof| CEO
    VD -->|draft + proof| CEO
    MEI -->|draft + proof| CEO
    NT -->|draft + proof| CEO
    P3 -->|draft + proof| CEO
    MJ1 -->|artifact + proof| CEO
    CEO -->|ready-to-post package| MJ
```

## Agent roster

| Agent | Job |
|---|---|
| **CEO** | Chief of Staff. Only entry point. Routes work, never executes it. Acts as CHECKER before anything reaches me. |
| **Xpert** | Daily X content: 3 remote AI job posts, 3 quote-reposts, and 1 X Article with a narrated short video. |
| **VideoDirector** | Short-form product and educational video for the HubMJ affiliate channel, against a written production manual and a platform-compliance checklist. |
| **MEIAdvisor** | Affiliate funnel (quiz + VSL) for Brazilian micro-entrepreneurs, kept separate from my personal brand. |
| **NutevoTraffic** | Organic traffic for that funnel (short video and captions), with disclosure and compliance rules baked in. |
| **Print3D** | 3D printing side business: brand, catalog, and storefront drafts. |
| **MJ1** | General assistant for one-off work. Not the front door of the operations team. |

Full role write-ups live in [`agents/`](agents/).

## Daily pipeline (America/Sao_Paulo)

Xpert prepares the day in the morning. The CEO reviews every package before it reaches me. I get a ready-to-post bundle at the right time: text, art, link, and proof.

| Time | What lands on my desk |
|---|---|
| ~06:30 | Xpert prepares the three job posts (text, art, official-page screenshot, link check). Target: ready by 08:15. |
| **08:30** | Job post 1 |
| **10:30** | Quote-repost 1 (one short casual sentence + source post) |
| **12:30** | Job post 2 |
| ~13:00 | Xpert starts the 19:00 package (Article, hook, narrated video, audio proof). Target: ready by 17:00. |
| **15:30** | Quote-repost 2 |
| **17:30** | Quote-repost 3 |
| **19:00** | Hook + X Article + narrated short video |
| **21:00** | Job post 3 |

A job post has a fixed shape: headline in CAPS, the work, the requirements, whether the listing is remote and open to Brazil, a clear "no guaranteed income" line, and it ends with only the bare job-specific referral link. Values come from the official listing, with a screenshot in `prova/`. The link is the referral URL for that job, never a generic referral page, and it is HTTP-tested so the referral query parameter still survives.

A 19:00 video does not ship silent. Narration is in Portuguese. Proof is `ffprobe` (video + audio stream) plus `ffmpeg` `volumedetect`, stored next to the narration script.

Queue layout:

```text
fila/YYYY-MM-DD/
  vaga-0830.md
  vaga-1230.md
  vaga-2100.md
  19h-gancho.md
  19h-artigo.md
  19h-narracao.txt
  19h-prova-audio.txt
  prova/check.json
```

A sanitized sample day is in [`examples/queue/sample-day/`](examples/queue/sample-day/).

## Operating rules

**No proof, no pass.** The CEO does not rewrite the specialist's work. It checks it. A package without a file, a screenshot, a number, or a source does not reach me. Failures go back as: failed (which rule), what I saw and where, what to fix.

**A mistake that happens twice becomes a rule.** The fix is written into the agent's job description, or turned into a script. It is not left as a reminder.

**Human in the loop.** Everything external is a draft. I approve, post, and receive payments. Agents do not publish, pay, delete, or sign up in my place. Identity sign-ups and security checks stay with me.

**Cost control.** I earn in BRL and AI tools are priced in USD, so usage caps are the real bottleneck. Routines run at most twice a day and stay silent when nothing changed. A step that always returns the same answer becomes a script. Handoffs between agents are short (from / to / goal / artifacts / decisions / open questions), never a full transcript, and at most two rounds.

Businesses stay separate: personal X, HubMJ video, the affiliate funnel, and the 3D printing brand do not share voice, audience, or accounts.

## Scripts

These are generalized versions of checks the team actually runs.

- [`scripts/check_links.py`](scripts/check_links.py) — request each URL, require HTTP 200, and confirm required query parameters are still present on the final URL after redirects.
- [`scripts/check_audio.sh`](scripts/check_audio.sh) — `ffprobe` for streams, `ffmpeg` `volumedetect` for loudness. Fails if there is no audio track or the file is effectively silent.

```bash
python3 scripts/check_links.py \
  'https://example.com/path?utm_source=referral&utm_medium=share' \
  --require utm_source,utm_medium

bash scripts/check_audio.sh examples/fixtures/test-tone.wav
```

Python 3 standard library only for the link checker. `ffprobe` and `ffmpeg` for the audio checker.

## What this is not

This is not a dump of the private workspace. Secrets, credentials, referral codes, internal IDs, private file paths, and personal data are stripped. Examples use placeholders such as `<JOB_ID>` and `<REFERRAL_CODE>`. I do not invent revenue or audience numbers.

## Em português

Eu opero o meu negócio digital com um time de 7 agentes de IA no Grok Bot. O CEO é a única porta de entrada: ele encaminha o trabalho e confere a prova. Sem prova, não passa. Erro repetido duas vezes vira regra, ou vira script. Tudo que é externo permanece rascunho até eu aprovar, postar e receber. O Xpert prepara o dia no X (3 vagas remotas de IA, 3 quote-reposts e 1 Article com vídeo narrado). Os outros agentes cuidam de vídeo curto, funil de afiliado, tráfego orgânico e um negócio de impressão 3D. Eu ganho em reais e as ferramentas de IA são cobradas em dólar, então o limite de uso é o gargalo real.

## License

MIT. See [LICENSE](LICENSE).

Built in public by [Marcus Junior](https://x.com/themarcusjr) · [github.com/Marcusvlajr](https://github.com/Marcusvlajr)
