# Training and adaptation

## What is the difference between pretraining and fine-tuning?
<!-- id: llm-pretraining-finetuning | related: llm-prompting-rag-finetuning, llm-bert, llm-catastrophic-forgetting, ml-overfitting -->

Pretraining teaches a model general language from a huge amount of unlabeled text. The labels come from the text itself: the next token, or a masked one. It is slow and expensive and is done once. Fine-tuning continues training on a smaller dataset for one task, domain or style. It is far cheaper, because the model already knows the language.

| | Pretraining | Fine-tuning |
| --- | --- | --- |
| Data | Web pages, books, code | Hundreds to many thousands of selected examples |
| Labels | From the text itself | Usually written or checked by people |
| Learning rate | Higher, with a schedule | Low |
| Result | A general base model | A model for your use |

Common kinds of fine-tuning:

- **Task fine-tuning:** train on labeled examples of one task.
- **Instruction tuning:** train on many instructions with good answers, so the model follows requests.
- **Preference tuning:** train on which of two answers people prefer, with RLHF or DPO.
- **Parameter-efficient tuning:** freeze the model and train small added parts. LoRA adds two small matrices to each chosen weight matrix.

**Example:** A 4096 × 4096 weight matrix has 16.8 million values. LoRA with rank 8 trains two matrices of 4096 × 8, which is 65,536 values, or 0.39%.

**Mock interview:**

**Interviewer:** What is the difference between pretraining and fine-tuning?

**Candidate:** Pretraining builds general language ability from raw text, by predicting the next token. Fine-tuning takes that model and trains it a bit more on examples of what I need. The first takes huge compute. The second can run on one GPU for a small model.

**Interviewer:** I have 2,000 labeled emails. Would you pretrain?

**Candidate:** No. 2,000 examples are far too few to learn a language. I would fine-tune a small pretrained encoder, and first check how a prompt to a larger model does.

**Interviewer:** What can go wrong in fine-tuning?

**Candidate:** Overfitting, because the dataset is small. I use a low learning rate, few epochs and early stopping on a validation set. The model can also lose general skills it had before, so I keep some general tests as well.

**Interviewer:** Your GPU cannot hold the gradients of the full model.

**Candidate:** Then I use LoRA. It freezes the original weights and trains two thin matrices per layer, often well under 1% of the parameters. I can also load the frozen weights in 4 bits, which is QLoRA.

**Follow-ups:**

- *"Is fine-tuning a good way to teach new facts?"* It is a weak one. It works better for behavior, format and style. For facts, especially ones that change, retrieve documents and put them in the prompt.

## How do you choose between prompting, RAG and fine-tuning?
<!-- id: llm-prompting-rag-finetuning | related: llm-pretraining-finetuning, llm-ir-summarization, llm-evaluation, llm-few-shot -->

Ask what is missing: clear instructions, knowledge or a skill.

| | Prompting | RAG (retrieval-augmented generation) | Fine-tuning |
| --- | --- | --- | --- |
| What you change | The instructions and examples in the input | The input too: a search adds matching passages | The model's weights |
| Fixes | An unclear task | Missing, private or changing facts | Behavior that prompts do not hold, or high cost per call |
| You need | Some test cases | A searchable collection of documents | Hundreds or more good examples, and training runs |
| Updating it | Edit the text | Update the index | Train again |
| Weak point | Limited by what the model knows | A bad search leads to a bad answer | Facts are hard to change and to trace |

Try them in that order, since each one costs more than the last. They also combine: a fine-tuned model can still receive retrieved passages. None of them stops made-up answers completely.

**Example:** Three jobs at a chain of gyms:

- Rewrite a class description in a friendlier tone: a prompt is enough.
- Answer "Is the pool in the north branch open on Sunday?": RAG, because opening hours change every month and the model has never seen them.
- Tag 200,000 member comments a day with one of 12 topics: fine-tune a small model on a few thousand tagged comments. It is cheaper per comment than a large prompted model.

**Mock interview:**

**Interviewer:** A museum wants an assistant that answers visitors' questions about its collection. Would you train a model on the catalog?

**Candidate:** No, I would use retrieval. Objects move between rooms and exhibitions change, so the facts must be easy to update. I also want each answer to link to the catalog entry it came from. Knowledge stored in weights has no such link.

**Interviewer:** Walk me through it.

**Candidate:** Ahead of time, I cut the catalog into one passage per object, compute an embedding for each and put them in an index. When a visitor asks something, I search the index with the question and place the best few passages in the prompt. The instructions say to use only those passages and to admit when they do not contain the answer.

**Interviewer:** A visitor asks about a vase and hears the wrong century. Where do you look?

**Candidate:** At the passages that were in the prompt. If the entry for that vase is not among them, the search failed: maybe the name is spelled differently, and keyword matching would help. If the entry is there with the right century, the model misread it, and I work on the instructions or try a stronger model. If the entry itself is wrong, the catalog needs fixing.

**Interviewer:** Is there any place for fine-tuning here?

**Candidate:** Maybe later, for style. If the museum wants answers in the voice of its guides and prompts drift away from it, a few hundred edited answers could teach that. The facts would still come from retrieval.

**Follow-ups:**

- *"With a very large context window, why not paste in all the documents?"* For a small set, that can be the simplest solution. For a large one, every question pays for all the tokens, it is slower, and models can miss details in long inputs. Retrieval also lets you apply access rights per document.

## How do zero-shot and few-shot prompting differ, and what can LLMs do with each?
<!-- id: llm-few-shot | related: llm-prompting-rag-finetuning, llm-gpt-series -->

_No answer yet._

## How do hyperparameters change the performance of an LLM?
<!-- id: llm-hyperparameters | related: llm-learning-rate-schedule, llm-batch-and-sequence -->

_No answer yet._

## Why use a learning rate schedule when training an LLM?
<!-- id: llm-learning-rate-schedule | related: llm-hyperparameters -->

_No answer yet._

## How do batch size and sequence length affect LLM training?
<!-- id: llm-batch-and-sequence | related: llm-hyperparameters, llm-training-memory -->

_No answer yet._

## What is gradient checkpointing, and what does it trade?
<!-- id: llm-gradient-checkpointing | related: llm-training-memory -->

_No answer yet._

## How can you cut the memory an LLM needs during training?
<!-- id: llm-training-memory | related: llm-gradient-checkpointing, llm-multi-gpu -->

_No answer yet._

## How is knowledge distillation applied to LLMs?
<!-- id: llm-distillation | related: llm-deployment, llm-pretraining-finetuning -->

_No answer yet._

## How do you prevent overfitting in an LLM?
<!-- id: llm-overfitting | related: ml-overfitting, ml-regularization, llm-pretraining-finetuning -->

_No answer yet._

## How do you choose hardware for training an LLM?
<!-- id: llm-training-hardware | related: llm-multi-gpu, llm-training-memory -->

_No answer yet._

## How is LLM training spread over several GPUs?
<!-- id: llm-multi-gpu | related: llm-training-hardware, llm-parallelization -->

_No answer yet._

## How is reinforcement learning used to train or tune LLMs?
<!-- id: llm-reinforcement-learning | related: llm-pretraining-finetuning -->

_No answer yet._

## What is catastrophic forgetting in LLMs, and how can it be reduced?
<!-- id: llm-catastrophic-forgetting | related: llm-pretraining-finetuning -->

_No answer yet._

## What role can GANs play in text generation?
<!-- id: llm-gans-for-text | related: llm-text-generation -->

_No answer yet._
