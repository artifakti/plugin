# Writing for a first-time reader

## The reader

A smart adult who has never met this topic. They read on a phone, maybe on a bus. They want the idea to click, not a textbook. They stop at the first wall of words or the first word they do not know.

Before you write each section, ask: "If this were the first time I heard of this, what would I need right now, and what can wait?"

## Default shape of the page

This is the default. Change it when the topic has a better shape (for example, a story in time for a historical idea, or "problem → fix" for a technique).

1. **Title and one line.** The title is the term. Under it, 1-2 sentences: what it is, in everyday words, and why anyone cares.
2. **The real-life anchor, with the first viz.** The everyday thing the reader can move, with the mechanism linked beside it (viz-patterns.md §1). The anchor may be a toy case that shows the core idea. It may bend the truth to stay simple. If it does, say so in one line with `<span class="tag">Simplified</span>` and what the real thing adds.
3. **How it works.** One step deeper. Now name the real parts. Each new technical word gets a `[[term]]` link the first time.
4. **A second example or a real-world case**, with a viz if it shows something the first did not.
5. **Common mix-ups** (optional, 2-4 bullets). What people confuse this with, and the difference.
6. **Recap.** 3-5 bullets the reader can repeat to a friend.
7. **Sources.** A short numbered list, as plain text with the address written out: links to other websites do not open in Artifakti's sandbox.

Each section heading states its point: "Faster throws fall farther away", not "Speed".

## Length

- Body text: 500-1300 words for the whole page. A small term can use 400.
- A paragraph: 2-4 sentences.
- A sentence: 20 words or fewer when you can. 25 at most.

If a section is long, the reader does not need all of it. Cut, or move the detail into the learning center.

## Plain words

- Short, common words: "use" not "utilize", "start" not "initiate", "about" not "regarding", "get" not "obtain".
- Active voice: "The server sends a reply", not "A reply is sent".
- One word for one thing, and one thing for one word. If you call it "the packet" once, do not call it "the message" later. Do not use "pressure" for two different pressures.
- No idioms, no jokes that need culture to get, no hype ("powerful", "revolutionary").
- Numbers with units and a size the reader knows: "7.9 km/s, about 23 times the speed of sound".
- An analogy is good when it carries the mechanism. Say where it breaks: "Unlike a real queue, ..."
- A process word ("splitting ATP", "the cover moves") says in plain words what happens. In a cycle, say what drives each step. Plain-looking words the reader may not know (molecule, protein, resting length) get plain words or a link.

## Technical words and the learning center

- Use a technical word only when the reader will need it again (later on the page, or when they read about the topic elsewhere). Otherwise say it in plain words.
- Link it the first time it appears in each section: `[[orbit]]`, or `[[orbit|orbits]]` for other text. Do not link every repeat.
- Every linked word has a glossary entry:
  - `term`: the word as a reader would look it up.
  - `short`: 1-2 sentences, at most 45 words, plain words, no other undefined jargon. Say what it is, then what it does or why it matters.
  - `example`: optional, one concrete case. "Example: the ISS goes around the Earth about every 90 minutes."
  - `see`: optional, 1-3 ids of related terms on the same page.
- Glossary text must make sense alone: the reader opens it from any place on the page.
- Typical count: 8-25 terms. If you need 40, the page explains too much at once.

### New-word budget (the newcomer stops at a wall of names)

- At most **2 new linked terms per paragraph** and **4 per section** (`build.py` warns). A term is new the first time the page links it.
- A chain of 3+ new names (a pathway, a signal relay, a protocol stack) does not go in a paragraph. If it is the mechanism the page promises (how the switch works), draw it: stations on one route, labelled with the text's names. Else a `Deeper` box (HTML below), at most 3 new names, each with its job in plain words. The body keeps the 1-2 names the reader needs later.
- If a term has a different everyday meaning (tetanus, power, stress, work, theory), say so in the body the first time: "tetanus (a normal full squeeze, not the disease)". Readers do not tap a word they think they know.
- Every unit the reader may not picture (µm, nm, ms) gets its name and an everyday size once in the body: "1 µm (a micrometre) is a thousandth of a millimetre; a hair is about 70 µm wide".
- Every percent says "of what" in words: "30% of the strongest pull", not "30%" alone.
- No bold or coloured words in the lede: they look tappable. Use `[[term]]` or plain text.

### Text and viz work together

- Before a viz, the text says what to look at, in the viz's label words: "In the picture, the grey arms are the free heads." Labels never rename a text term.
- A `Deeper` box or an aside refines the body, never contradicts it. If the deeper fact changes the story, fix the body text (`build.py` warns on "actually", "in fact", "not directly").
- First pass short: each section opens with 1-2 sentences that state its point. Skippable detail goes in a `Deeper` box.

## Causes and numbers

- **Because.** Every cause claim ("X turns into Y", "only", "even when", "half … a quarter") gets a one-line because with an everyday picture. Take the mechanism from the research fact sheet, with its source. Never invent one.
- **One quantity, one number.** The same quantity at the same settings shows the same value everywhere: body, captions, read-outs, charts. When a value changes with a condition (theory or practice, shut or flowing, temperature), name the condition at every mention, and link the values once in one sentence.
- **Hidden conditions.** A rule that holds only under a condition states the condition where the page first gives the rule.

## Honesty

- Mark each simplification. Do not let a toy example stand as the full truth.
- Facts, numbers and dates come from the research. Do not write a number you did not check.
- If experts disagree, say so in one line and do not pick a side without a reason.

## HTML you can use in body.html

```html
<header class="band">                          <!-- first screen: title, one line, first viz -->
  <h1>Orbit</h1>
  <p class="lede">...</p>
  <figure class="viz" id="v1">...</figure>
</header>

<section class="band">
  <div class="duo">                            <!-- text beside a viz on a laptop, stacked on a phone -->
    <div class="prose"><h2>...</h2><p>...</p></div>
    <figure class="viz" id="v2">...</figure>
  </div>
</section>

<section class="band"><div class="prose">
  <h2>...</h2>
  <p>... <span class="tag">Simplified</span> ...</p>
  <div class="aside"><p>A side box: a real-world case or a warning.</p></div>
  <details class="deeper"><summary>Deeper: the full relay, step by step</summary>
    <p>Optional detail: a chain of names, an exception, the real numbers.</p></details>
  <ul class="recap"><li>...</li></ul>
</div></section>

<footer class="band src"><div class="prose"><h2>Sources</h2><ol><li>Name, publisher (example.org/page)</li></ol></div></footer>
```


`.duo.flip` puts the viz on the left on a laptop. Add page-only classes in `theme.css` when you need them.
