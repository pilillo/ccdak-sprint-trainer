# CCDAK sprint trainer

A free, single-page study tool for the **Confluent Certified Developer for Apache Kafka (CCDAK)** exam, built for short study sessions.

**Try it:** https://pilillo.github.io/ccdak-sprint-trainer/

## How it works

- **Learn first.** 32 illustrated micro-lessons (3–5 minutes each), grouped by exam domain. Each has a diagram, the key configs with their defaults, common exam traps and a recap, and ends with a 10-question quiz on the same topic. The lessons are plain Markdown in [`lessons/`](lessons/), so you can also read them here on GitHub.
- **Opens on a start card.** Nothing is timed until you choose to start.
- **10-question sprints**, about 5 minutes each, in **focus mode**: only the question is on screen. Press `Esc` to see the whole page.
- **Instant feedback.** Every answer comes with a short explanation.
- **Spaced repetition.** Questions you get right come back after 1, 3, 7, 16 and 35 days. Misses come back at the end of the sprint and stay in "due today". If you got one right by luck, press **I guessed**.
- **Mock exam.** 60 questions in 90 minutes, weighted by exam domain, with no feedback until the end. Then you get a score per domain and per topic, and a review of every question you missed.
- **Exam-style questions.** Situations, code snippets to read, and "choose two" questions like the real exam. The right answer is no longer given away by being the longest option.
- **Keyboard friendly.** Press `1`–`5` to answer, and `Enter` to check a choose-two answer or go to the next question.
- **Mastery per topic.** Click a topic to drill only that topic, or press **Review due today** for the questions scheduled for today.
- **Cheat sheets.** One short card per topic, for days when a quiz is too much.
- Progress is saved in your browser only (localStorage). No accounts and no tracking.

The bank has 322 original questions across 14 topics: fundamentals and KRaft, producers, consumers, topics and storage, Kafka Streams, Kafka Connect, Schema Registry, ksqlDB, security, monitoring, testing, CLI and administration, scaling and deployment, and REST Proxy. ksqlDB and REST Proxy aren't in the current exam outline, so their lessons are marked optional and the mock exam leaves them out. [SYLLABUS.md](SYLLABUS.md) maps every item of the official outline to its lesson.

## How questions are picked

**Sprints (10 questions).** Each question gets a priority:
1. **Due for review** comes first. The more overdue a question is, the higher its priority.
2. **New** (never seen) comes next.
3. **Practice again** (seen and not yet due) comes last.

A little randomness is added so sprints don't repeat. Each question shows which of these three reasons picked it. Topic drills follow the same rules, limited to one topic.

**Spaced repetition.** A right answer moves a question up one box. It then comes back after 1, 3, 7, 16, then 35 days. A miss, or a right answer marked **I guessed**, sends it back to the start, so it's due again the same day. Misses also repeat once at the end of the sprint.

**Mock exam (60 questions).** The exam is stratified by exam domain. Each domain gets a fixed number of questions, in proportion to the weights reported for the current exam outline. Within a domain, questions are chosen at random, ignoring your history.

| Exam domain | Weight | Questions | Topics in this trainer |
|---|---|---|---|
| Application development | 28% | 17 | Producers, Consumers, Schema Registry, Security |
| Kafka fundamentals | 23% | 14 | Fundamentals, Topics & storage |
| Kafka Connect | 15% | 9 | Kafka Connect |
| Observability | 13% | 8 | Monitoring |
| Kafka Streams | 12% | 7 | Kafka Streams |
| Application testing | 8% | 5 | Testing, CLI & admin, Scaling & deployment |

The weights come from public descriptions of the exam outline. Confluent can change them, so check the official exam guide. To change them, edit `D` in `index.html`; the quotas are recalculated automatically.

See [SYLLABUS.md](SYLLABUS.md) for the full list of concepts, as a checklist.

## Run it locally

There's no build step, but the lessons load with `fetch`, so serve the folder instead of opening the file directly:

```bash
python3 -m http.server
# then open http://localhost:8000
```

## Defaults are checked against the docs

Every config default the trainer states (lesson tables, lesson text, question explanations, cheat sheets) is checked against the official documentation:

- `tools/fetch_defaults.py` downloads the config reference pages from the **Confluent Platform docs** (the primary source, since CCDAK is Confluent's exam) and the **Apache Kafka docs**, and saves every default to `data/confluent-config-defaults.json` and `data/kafka-config-defaults.json`.
- `tools/check_defaults.py` compares the trainer with those files, using Confluent's value first and Apache Kafka's only for settings Confluent doesn't document. It fails on any mismatch.
- A GitHub Action runs the check on every push, and downloads the docs again every Monday. It fails if a default changed upstream.

```sh
python3 tools/fetch_defaults.py   # refresh data/ from the docs
python3 tools/check_defaults.py   # add -v to see every comparison
```

## Contributing

Found a wrong answer, an outdated fact or a confusing explanation? Open an issue or a pull request. Lessons are Markdown files in `lessons/`, listed in order in `lessons/index.json`. The questions are in the `RAW` array in `index.html`. Each one is written as `[topic, question, [correct, wrong, wrong, wrong], explanation]`, and the options are shuffled when shown. For a choose-two question, list both correct options first and add `2` as a fifth field. Put code between triple backticks inside the question text. Keep the correct option about as long as the wrong ones. If you state a default, run `python3 tools/check_defaults.py` before you commit.

## Disclaimer

This project is not affiliated with, endorsed by, or sponsored by Confluent, Inc. or the Apache Software Foundation. Confluent and CCDAK are trademarks of Confluent, Inc. Apache Kafka and Kafka are trademarks of the Apache Software Foundation.

All questions are original practice material written from public Apache Kafka and Confluent documentation. They are **not** real exam questions, and passing them doesn't guarantee passing the exam. Check the official exam details at https://www.confluent.io/certification/.

## License

[MIT](LICENSE)
