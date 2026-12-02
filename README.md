# Maple Street front desk

Ask about hours, a service, or a price, and get an answer from the business's own pages.

[Live demo](https://front-desk.roxanatapia.dev/) · [Watch the demo](https://youtu.be/pK46NvuIJOg) · [Read the case](https://roxanatapia.dev/cases/front-desk/)

<img src="docs/screenshots/readme-chat.png" alt="A drain cleaning question, the price from the Pricing page, and the excerpt that price came from" width="560">

```mermaid
flowchart LR
  classDef data fill:#e7f6ee,stroke:#2f6f4e,color:#163024
  classDef code fill:#eef3fb,stroke:#3d5278,color:#1b2433
  classDef ai fill:#fde8f0,stroke:#9d174d,color:#3a1024
  classDef done fill:#fbf6ee,stroke:#8a6840,color:#2c2418

  subgraph from ["Where the answers come from"]
    direction LR
    Pages["📄 Six business pages"]:::data --> Read["📖 Read the visible words"]:::data
  end

  subgraph middle ["Plain code and hosted AI"]
    direction LR
    Spot["🔎 Plain code for urgent and known cases"]:::code --> Write["✍️ Hosted AI, when a key is set"]:::ai
  end

  subgraph checked ["How every answer is checked"]
    Done["✅ Price matches the pages, or no guess"]:::done
  end

  from --> middle --> checked
```

- The six business pages are read for the words a visitor can see.
- An urgent message is answered in plain code, and the pages are not read for it. Hosted AI writes an open question only when a key is set.
- A price goes out only when those pages state it near the service asked about.

## 🧩 The problem

A plumbing shop gets the same questions over and over: the hours, a price, a Saturday booking, and the occasional burst pipe.

This demo front desk is for Maple Street Plumbing, a fictional plumbing business. A visitor asks in plain language. The reply comes from the business's own pages, an urgent message gets a fixed reply to call the business, and a price appears only when those pages state it.

## 🗂️ Repo structure

```text
sample-site/               The six pages: home, services, pricing, hours, service area, contact
demo/                      The chat page
scripts/
├── demo_chat.py           Serves the chat, and starts the pages with it
├── front_desk.py          Urgent check, pages, answer, then the price check
├── urgent_reply.py        Fixed reply for an urgent message
├── read_pages.py          Reads the visible words on each page
├── answer_reply.py        Chooses the reply
├── price_reply.py         Checks every price against the pages
├── chat_limit.py          Counts messages that reach hosted AI
└── answer_kinds/          One file for each kind of reply
docs/                      Behaviour, agreements, setup, and handover
tests/                     Automated tests
```

An urgent message, and a question that is clearly about something else, never call hosted AI. The price check is plain code too. Hosted AI writes an open question only when a key is set. Without a key, a stand-in answers the agreed test questions. That stand-in is not hosted AI.

## 🛠️ How I work

Each change is its own issue and pull request that I review and merge, with automated tests on every change. Work is delivered in milestones, with handover notes.

What a visitor gets back is in [How the assistant behaves](docs/behaviour.md). The pages, the urgent words, and the agreed test questions are in [What we've agreed](docs/agreements.md).

### 🌱 My principles

- Plain code where it's enough, AI only where it adds value.
- Every answer is traceable to the business's pages, or it says it doesn't know.
- One issue, one pull request, automated tests on every change, and I review and merge.
- Client data stays private, and hosted AI is used only with the client's OK.
- You get code you can run yourself, with docs for your team and your developers.

## ▶️ Run it yourself

```bash
git clone https://github.com/RoxanaTapia/maple-street-front-desk.git
cd maple-street-front-desk
python3 scripts/demo_chat.py
```

It prints `Demo chat at http://127.0.0.1:8080`. Open that address. The pages start with the chat, so there is nothing else to run. Stop it with Ctrl+C.

Set `ANTHROPIC_API_KEY` when you want hosted AI. The settings are listed in [.env.example](.env.example). If port 8080 is already in use, set `DEMO_PORT` to another port.

The public chat allows 200 messages a day to reach hosted AI, and 20 from one visitor. The day runs from midnight to midnight in Berlin. The count is kept in memory, so a restart starts it again. `CHAT_DAILY_LIMIT` and `CHAT_VISITOR_DAILY_LIMIT` change those caps. At either cap, the visitor is asked to come back tomorrow or book a call on roxanatapia.dev, and hosted AI is not called. An urgent message still gets the fixed reply.

[How it works](docs/how-it-works.md) · [Setup guide](docs/setup-guide.md) · [Versions](docs/developer-guide.md#versions-it-was-tested-on) · [License](LICENSE)
