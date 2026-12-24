# The first question

This file is all you need for the first message. Do not open another reference before the user answers.

## The first question (from our runs, not in the source)

Ask with the multiple-choice tool, in the user's language. The tool can show **two questions in one message**: this is the one place where you use that, so that the start costs the user one answer. A client that shows only one question at a time: the demo question first.

**Question A: a demo or a real agent?** Leave it out when the user already said it: "a demo", "something simple", "for tomorrow's event" is a demo; a business that wants its calls answered, its systems connected or an older agent replaced is a real agent. "Quickly" alone, or signs of both: ask.

"What do you want to have at the end of today?"

| Button | Description on the button | What you do next |
|---|---|---|
| A quick demo, about 10 minutes | I decide everything from your website. It answers questions, takes messages and leads to one link. Not for real customers yet | load `nfb-demo` and leave this stage |
| A real agent, 1 to 2 hours of joint work | Your scenarios, your systems, tests. It can take real calls | stage 1, as below |

Recommend neither: both are right, for different wishes. A demo can become the real agent later, so nobody chooses wrong; say this when the user hesitates. A user who chose the demo gets **no** interview.

**Question B: the website.** Skip it if the user already gave a website, a document or a description.

**Question:** "What can I study first to learn about your business?" In the question, say that a link can go straight into the free-text field.

| Button | Description on the button | What you do next |
|---|---|---|
| I have a website | Paste the link in the text field or in the next message | get the link, start the crawl, send the welcome message |
| Google Maps page | For a business with no site of its own | the same, with the Maps page |
| No website, I have documents | Requirements, a price list, instructions, a presentation | ask for the link or the files, read them in the background, send the welcome message |
| No website, I will describe it | Two sentences are enough | ask what the business does and in which country, then send the welcome message |

If the user pressed a button without a link, ask for that one thing in a short message.

After the answer: a demo, load `nfb-demo`. A real agent, open `website-and-connectors.md`.
