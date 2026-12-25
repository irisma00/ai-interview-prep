# Model families

## What is BERT, and why did it matter?
<!-- id: llm-bert | related: llm-transformer, llm-encoder-decoder, llm-pretraining-finetuning, nlp-embeddings -->

BERT (Bidirectional Encoder Representations from Transformers, Google, 2018) is an encoder-only transformer. It reads a text in both directions at once and returns a contextual vector for each token. It mattered because one pretrained model, with a small output layer and a short fine-tuning run, set new best results on many language tasks at once.

It was pretrained on books and English Wikipedia with two tasks:

- **Masked language modeling:** 15% of the tokens are selected for prediction. Of those, 80% become `[MASK]`, 10% become a random token and 10% stay the same.
- **Next sentence prediction:** decide whether the second text really follows the first.

| | Layers | Hidden size | Heads | Parameters |
| --- | --- | --- | --- | --- |
| BERT Base | 12 | 768 | 12 | 110 million |
| BERT Large | 24 | 1024 | 16 | 340 million |

**Example:** To classify support tickets, put a linear layer on the final vector of the special `[CLS]` token and train the whole model for a few epochs on labeled tickets.

**Mock interview:**

**Interviewer:** What is BERT?

**Candidate:** A transformer encoder pretrained on plain text. It hides some words and learns to predict them from both sides. After that, you add a small layer for your task and fine-tune on a few thousand labeled examples.

**Interviewer:** Why is it called bidirectional?

**Candidate:** Each token attends to the words on its left and on its right in the same layer. A GPT model sees only the left side, because it must predict what comes next.

**Interviewer:** Can BERT write text?

**Candidate:** Not well. It fills gaps but was not trained to continue a text from left to right. For writing I would use a decoder model.

**Interviewer:** With today's LLMs, would you still use it?

**Candidate:** Yes, or one of its successors. For classification, tagging or embeddings at high volume, a small encoder is much cheaper and faster than a large decoder. The limit to remember is the input length of 512 tokens.

**Follow-ups:**

- *"Why replace some selected words with a random word, and not always with the mask token?"* The mask token never appears in real use. If it were the only case, the model would learn good vectors only when it sees a mask. The random and unchanged words make it build a useful vector for every token.

## What changed between GPT-3 and GPT-4?
<!-- id: llm-gpt3-vs-gpt4 | related: llm-gpt-series, llm-evaluation, llm-context -->

GPT-3 (2020) and GPT-4 (2023) are both transformer models from OpenAI that are pretrained to predict the next token. GPT-4 scores far higher on exams and benchmarks, can take images as well as text, and was further trained with human feedback. OpenAI did not publish its size, architecture details or training compute, so any parameter count quoted for it is not official.

| | GPT-3 | GPT-4 at launch |
| --- | --- | --- |
| Published parameter count | 175 billion | Not disclosed |
| Input | Text | Text. Image input was a research preview, not open to the public |
| Context window | 2,048 tokens | 8,192 tokens, with a 32,768 version |
| Training after pretraining | None in the original model | Reinforcement learning from human feedback |

The GPT-4 technical report compares it with GPT-3.5, the model in between: 86.4% against 70.0% on MMLU (multiple-choice questions in many subjects) and 67.0% against 48.1% on HumanEval (Python coding problems). The report also says that GPT-4 still hallucinates and makes reasoning errors.

**Example:** GPT-3 often needed several worked examples in the prompt to do a task. An instruction-tuned model such as GPT-4 usually follows a plain request.

**Follow-ups:**

- *"Do higher benchmark scores mean it will be better for my task?"* Not always. Test both on your own examples and compare quality, cost and speed.
- *"Why be careful with public benchmarks?"* The questions may be in the training data, which inflates the score. Small changes in the prompt also move results.

Sources: [GPT-3 paper](https://arxiv.org/abs/2005.14165), [GPT-4 technical report](https://arxiv.org/abs/2303.08774), [GPT-4 launch page](https://openai.com/index/gpt-4-research/) for the image input and the context sizes.

## How do the GPT models work?
<!-- id: llm-gpt-series | related: llm-gpt3-vs-gpt4, llm-transformer -->

_No answer yet._

## What is the main idea of T5?
<!-- id: llm-t5 | related: llm-encoder-decoder, llm-bert -->

_No answer yet._

## What does RoBERTa change compared with BERT?
<!-- id: llm-roberta | related: llm-bert -->

_No answer yet._

## How is masking used in models such as BERT?
<!-- id: llm-masking | related: llm-bert, llm-attention -->

_No answer yet._
