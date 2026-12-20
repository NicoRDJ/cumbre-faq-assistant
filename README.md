# Cumbre · FAQ assistant

Chat assistant that answers from a business FAQ, shows its source and hands over to a person when unsure. It uses BM25 retrieval, not a language model.

> Concept project: the brand, products and data are fictional.

![Preview](docs/preview.jpg)

## Features

- No API key and no server needed
- Confidence threshold instead of guessing
- Answers editable in one JSON file
- Tests for matching and handover

## Stack

JavaScript · HTML · CSS

## Run it

```bash
python3 -m http.server 8000
# open http://localhost:8000
```
```bash
node --test
```
