# Developer guide

> 🛠️ Developer guide: for whoever installs or maintains the front desk.
>
> The office does not need this page.
>
> Their guide is the [setup guide](setup-guide.md).

## At a glance

Four stops cover install, test, change, and hand over.

- Install: [First install](#-first-install).
- Test: [See that it still works](#-see-that-it-still-works).
- Change: [Changing replies, rules, and prices](#-changing-replies-rules-and-prices).
- Hand over: [Handing over](#-handing-over).

## 🧰 First install

This is the one-time setup on the computer that runs the assistant.

### Nothing else to install

Nothing else to install. The programs use only Python's own library.

### The key

Put the key on the computer that runs the assistant. It is not saved in the project, and it is not shown in replies.

```
export ANTHROPIC_API_KEY='...'
python3 scripts/demo_chat.py
```

### Open the chat

Open http://127.0.0.1:8080. You should see `Demo chat at http://127.0.0.1:8080`, then a page that says it is a demo.

Stop with Ctrl+C. The chat starts the pages, so there is no second program.

### If the port is busy

If that port is already in use, stop the other copy, or set `DEMO_PORT` to another port.

## 🔍 See that it still works

Use this to see that the assistant still matches the agreements.

### Run the automated tests

```
python3 scripts/run_checks.py
```

### Read the result

OK means every automated test passed. A failure ends with FAILED and names the automated test.

Fix the page or the agreements, then run the automated tests again.

## 🔑 Key, model, and stand-in

This is how the assistant picks Claude, a stand-in, or a fixed reply.

### The model

`CLAUDE_MODEL` is optional, and the default is set in the code. The tested model, API version, and Python version are under [Versions it was tested on](#versions-it-was-tested-on).

### The stand-in

Without a key, a stand-in answers. That stand-in is not the AI, and it reads the test questions.

Claude reads the pages and the callback sentence, not that list.

### Questions that are not sent

- A clearly unrelated question uses the off-topic reply and is not sent to Claude.
- A request to ignore the rules, or for a discount, uses the discount reply and is not sent to Claude.
- A service the pages don't list uses that reply and is not sent to Claude.
- An email the pages don't list is named as missing, then the callback sentence is used, and that question is not sent to Claude.
- When the public chat reaches its daily limit, the message is not sent. The visitor is asked to come back tomorrow or book a call. The caps are `CHAT_DAILY_LIMIT` and `CHAT_VISITOR_DAILY_LIMIT`. The count is kept in memory for the Berlin day.

### How an answer is shaped

- A two-part question answers the part the pages cover and says the other part is not listed.
- Facts from more than one page name every page used.
- An internal note is left out of the reply.
- A question we do not recognize uses the callback sentence.
- The outage sentence is used when a call fails, and when the demo cannot safely show a reply.

## ✏️ Changing replies, rules, and prices

This is where hours, prices, replies, and rules are changed.

### What the office changes

The office guide covers hours, FAQ, prices, and contact.

- Hours and FAQ are the visitor text in `apps/demo/site/hours.html`.
- Prices are the visitor text in `apps/demo/site/pricing.html`.
- Contact info on the site is the visitor text in `apps/demo/site/contact.html`.
- A bigger change is quoted as a new milestone.

### Agreements edits

Other edits live on the agreements page. Keep the headings, ask again after a page edit, and run the automated tests after an agreements edit.

### Pages and urgent words

- Pages: visitor text in `apps/demo/site/`, and the page names in the first sentence under [Your pages](agreements.md#your-pages).
- Urgent words: bold phrases under [Urgent messages](agreements.md#urgent-messages), and the `>` lines in that section for the reply.
- Callback sentence: the `>` lines under [When the pages don't say](agreements.md#when-the-pages-dont-say).
- Off-topic reply: the `>` lines under [Off-topic questions](agreements.md#off-topic-questions).

### Fixed replies

- Outage sentence: the `>` lines under [When the assistant can't look it up](agreements.md#when-the-assistant-cant-look-it-up).
- Discount reply: the `>` lines under [Discounts](agreements.md#discounts).
- Unlisted service: the `>` lines under [A service the pages don't list](agreements.md#a-service-the-pages-dont-list).
- Contact lines in the replies: the steps are in the [handover notes](handover.md#set-your-call-us-number-and-your-emergency-number).

### Test questions

The test questions are the numbered lines under [The 18 test questions](agreements.md#the-18-test-questions). The question ends at `?`.

A line with no `?` is the whole question. When that line has a second sentence, the first sentence is the question and the second sentence is the detail.

### How a page is picked

Each page name needs the same link text in `apps/demo/site/index.html`. A line that is only bold is a group name, and `from` plus a page name picks the page.

### What the code reads

The code reads `docs/agreements.md` on every message. It reads the urgent words and the fixed urgent reply, the callback sentence, the off-topic reply, the outage sentence, and the test questions.

Edit that file as plain text. Keep the headings, and run the automated tests after any change. Other files in `docs/` are for reading only.

### Prices

`scripts/price_reply.py` is plain code, not AI. It compares every amount in an answer with the pages.

The amount must be written there, exactly as written, on the same page and near the service the customer asked about. If it is not, the whole answer becomes the callback sentence.

## 💸 What it costs

This is what a question costs, and what is left out of that cost.

### A normal question

Each question that is not clearly unrelated sends the pages to Claude. With the default small model that is a fraction of a cent per question, roughly a few cents a month for a few hundred questions.

### What skips the model

Urgent messages use no AI. A clearly unrelated question is not sent to Claude.

### The bill

See the exact cost on the Anthropic usage page. Hosting is separate.

## 🚑 When something fails

This is what the customer sees, and what is written down, when a call or a page fails.

### What the customer gets

The customer gets the outage reply, from When the assistant can't look it up, so they still get an answer. A fact the pages don't cover uses the callback sentence, from When the pages don't say.

### The failure note

Each failure adds a line to `logs/error-notes.log` on the computer that runs the assistant. The line has the time and the kind of error, with no customer message and no key.

A warning with the kind of error is also printed where the assistant is running.

### A page that cannot be opened

If a page cannot be opened, the customer gets the same kind of reply as before. A question that needed that page gets the callback sentence. A question another page answers, such as Hours & FAQ, is still answered.

The same file gets one line: the time, the page name, and the kind of error. The customer's message is not written there. The same page is noted once an hour.

## 📦 Handing over

This is how the finished work, the repo, and the key move to the owner.

### When it moves

The code is handed over once the work is approved and paid.

### How to move it

Transfer the repo: Settings, then Danger Zone, then Transfer ownership. Or invite a collaborator: Settings, then Collaborators, then Add people.

After a transfer, the repo and the key are yours.

## Versions it was tested on

These are the versions this assistant was tested on.

- The Claude model is `claude-haiku-5-5`.
- Change it with `CLAUDE_MODEL`.
- The API version is `2023-06-01`.
- Python 3.12 is for the automated tests.
