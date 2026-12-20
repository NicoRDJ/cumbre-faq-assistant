# Cumbre · FAQ chat assistant

A chat assistant for a climbing gym. It answers from the gym's own FAQ, shows where each answer came from and passes the visitor to a person when it does not know. The wall and holds were modelled and rendered in Blender.

> Concept project: the gym and its data are fictional.

![Preview](docs/preview.jpg)

## What is in it

- **Retrieval without a model:** BM25 search over `faq.json`, so there is no API key and no running cost
- **Shows its work:** the source of each answer and how strongly each FAQ entry matched
- **Hands off** off-topic questions to a contact form (in the demo, nothing is sent)
- **Rich answers** for prices, opening hours and bookings
- Topic buttons shaped as climbing holds, and an open or closed indicator

## Stack

HTML · CSS · JavaScript · Blender (Cycles)

## Run it

```bash
python3 -m http.server 8000      # then open http://localhost:8000
node --test tests/search.test.js
```

To render the wall again, see `tools/render.py`.
