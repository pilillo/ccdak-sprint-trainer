# CCDAK sprint trainer

A free, single-page study tool for the **Confluent Certified Developer for Apache Kafka (CCDAK)** exam, built for short study sessions.

**Try it:** https://pilillo.github.io/ccdak-sprint-trainer/

## How it works

- **10-question sprints**, about 5 minutes each, in **focus mode**: only the question is on screen. Press `Esc` to see the whole page.
- **Instant feedback.** Every answer comes with a short explanation.
- **Spaced repetition.** Questions you get right come back after 1, 3, 7, 16 and 35 days. Misses come back at the end of the sprint and stay in "due today". If you got one right by luck, press **I guessed**.
- **Mock exam.** 60 random questions in 90 minutes, with no feedback until the end. Then you get a score per topic and a review of every question you missed.
- **Keyboard friendly.** Press `1`–`4` to answer and `Enter` for the next question.
- **Mastery per topic.** Click a topic to drill only that topic, or review just your mistakes.
- **Cheat sheets.** One short card per topic, for days when a quiz is too much.
- Progress is saved in your browser only (localStorage). No accounts and no tracking.

The bank has 161 original questions across 12 topics: fundamentals and KRaft, producers, consumers, topics and storage, Kafka Streams, Kafka Connect, Schema Registry, ksqlDB, security, monitoring, CLI and administration, and REST Proxy.

See [SYLLABUS.md](SYLLABUS.md) for the full list of concepts, as a checklist.

## Run it locally

It's a single HTML file with no build step. Open `index.html` in a browser.

## Contributing

Found a wrong answer, an outdated fact or a confusing explanation? Open an issue or a pull request. The questions are in the `RAW` array in `index.html`. Each one is written as `[topic, question, [correct, wrong, wrong, wrong], explanation]`, and the options are shuffled when shown.

## Disclaimer

This project is not affiliated with, endorsed by, or sponsored by Confluent, Inc. or the Apache Software Foundation. Confluent and CCDAK are trademarks of Confluent, Inc. Apache Kafka and Kafka are trademarks of the Apache Software Foundation.

All questions are original practice material written from public Apache Kafka and Confluent documentation. They are **not** real exam questions, and passing them doesn't guarantee passing the exam. Check the official exam details at https://www.confluent.io/certification/.

## License

[MIT](LICENSE)
