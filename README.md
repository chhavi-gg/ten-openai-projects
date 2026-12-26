# Ten OpenAI Projects

![Ten projects from rewriting a message to a quiz on a web page](docs/cover.jpg)

Ten small projects, from rewriting one message to a quiz on a web page. Each is one short Python file, and every one runs **without a key**, using example replies.

| Before you start | |
| --- | --- |
| **Who it's for** | Beginners who want to build with AI this weekend, and are choosing OpenAI's model |
| **Know first** | Simple Python, such as steps 1 to 4 of [Python for AI](https://github.com/chhavi-gg/python-for-ai-step-by-step) |
| **Why it matters** | A model in a chat window helps one person. The same model inside your own small tool can help everyone you share it with |
| **At the end** | Ten small tools, and the start of a portfolio |
| **Time and cost** | 30 to 60 minutes each. Free with the example replies. Using the real model needs a key and may cost money |

## Start

You need [Python](https://www.python.org/downloads/) 3.10 or newer.

```bash
git clone https://github.com/chhavi-gg/ten-openai-projects.git
cd ten-openai-projects
python 1_rewrite.py
```

To use the real model, run `python -m pip install openai`, [get a key](https://platform.openai.com/api-keys) and set it. On Mac or Linux: `export OPENAI_API_KEY="your key"`. In PowerShell: `$env:OPENAI_API_KEY = "your key"`. Real requests cost money, so check the [price list](https://developers.openai.com/api/docs/pricing) and set a spending limit first.

## Basic

### 1. Say it better

![How it works](docs/1.jpg)

```bash
python 1_rewrite.py "send me the file now" "polite but firm"
```

**You learn:** Give the model a job, a tone and a limit. Keep your rules apart from the text it works on. [Read the code](1_rewrite.py)

### 2. Sort reviews

![How it works](docs/2.jpg)

```bash
python 2_sort_reviews.py data/reviews.txt
```

**You learn:** Ask for data in a fixed shape, and your code can count it and save it. [Read the code](2_sort_reviews.py)

### 3. Turn notes into flashcards

![How it works](docs/3.jpg)

```bash
python 3_flashcards.py data/lesson.md
```

**You learn:** Make the model quote its source, then let code check that the quote is real. [Read the code](3_flashcards.py)

## Middle

### 4. Describe a photo

![How it works](docs/4.jpg)

```bash
python 4_photo_words.py
```

With a key, add your own photo: `python 4_photo_words.py photo.jpg`.

**You learn:** Send a picture, and get words for people who can't see it. [Read the code](4_photo_words.py)

### 5. Split a bill

![How it works](docs/5.jpg)

```bash
python 5_split_bill.py "2400 for 5 of us, 10% tip, Asha pays double"
```

**You learn:** Let the model read the words and let your code do the sums. [Read the code](5_split_bill.py)

### 6. Find the same question

![How it works](docs/6.jpg)

```bash
python 6_same_question.py data/questions.txt
```

**You learn:** Turn text into numbers that hold its meaning, and compare them. [Read the code](6_same_question.py)

### 7. Search the web

![How it works](docs/7.jpg)

```bash
python 7_search_web.py "What changed in space news this week?"
```

**You learn:** Let the model look things up, and always show where the answer came from. [Read the code](7_search_web.py)

## Advanced

### 8. Ask a spreadsheet

![How it works](docs/8.jpg)

```bash
python 8_ask_data.py "Which city sold the most?" data/sales.csv
```

**You learn:** The model writes the question for the database. Your code makes sure it can only read. [Read the code](8_ask_data.py)

### 9. Compare models

![How it works](docs/9.jpg)

```bash
python 9_compare_models.py
```

**You learn:** Don't guess which model you need. Test them on your own cases, then look at the price. [Read the code](9_compare_models.py)

### 10. A quiz app

![How it works](docs/10.jpg)

```bash
python 10_quiz_app.py
```

Then open `http://localhost:8000`.

**You learn:** Everything together: a page, a server, and answers that stay on the server so nobody can peek. [Read the code](10_quiz_app.py)

## If something goes wrong

| What you see | What to do |
|---|---|
| `First run: python -m pip install openai` | You set a key, so it needs the package. Run that line. |
| `401` or "invalid key" | Copy the key again and set it in the same window you run Python in. |
| `429` | You've run out of credit or sent too much at once. Check your billing page. |

## Good to know

- The code is tested against a stand-in for OpenAI, not with a paid key yet. If a step fails for you, please open an issue.
- `gpt-6.2-sol` is the model. Set `OPENAI_MODEL` for another one.

## Three ideas to try

- **Easy:** Change project 1 to write in the tone you use at work.
- **Medium:** Make project 2 sort reviews of a shop you know, and count what people complain about.
- **Harder:** Turn project 10 into a quiz for one real class, and ask them what was unclear.

## Where this is used at work

Sorting reviews, describing photos and asking questions of a spreadsheet are common first AI tasks in support, marketing and operations teams.

## Next step

Build something that acts, not only answers: [Ten AI Agent Projects](https://github.com/chhavi-gg/ten-agent-projects). You don't need the Gemini and Claude sets too, because the ideas are the same. The whole route is in [the AI path](https://github.com/chhavi-gg/agentic-ai-learning-path).

## Check your changes

```bash
python -m unittest
```

Next: [Ten Gemini Projects](https://github.com/chhavi-gg/ten-gemini-projects) · [Ten AI Agent Projects](https://github.com/chhavi-gg/ten-agent-projects) · [MIT licence](LICENSE)
