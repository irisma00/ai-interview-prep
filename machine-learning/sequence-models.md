# Sequence models

## What kinds of recurrent neural networks are there?
<!-- id: ml-rnn-variants | related: ml-lstm, ml-lstm-vs-transformer, ml-vanishing-gradient -->

A recurrent neural network (RNN) reads a sequence one step at a time and carries a hidden state forward: $h_t = \tanh(W x_t + U h_{t-1} + b)$. The variants change the cell or the direction.

- **Plain RNN:** one hidden state. It forgets long-range information because gradients vanish.
- **LSTM:** adds a cell state and three gates.
- **GRU:** two gates and no separate cell state, so it has fewer parameters than an LSTM.
- **Bidirectional RNN:** one pass forward and one backward, joined at each step.
- **Deep RNN:** several recurrent layers on top of each other.
- **Encoder-decoder:** one RNN reads the input and another writes the output.

They also differ by input and output shape. Sentiment is many to one, image captioning is one to many, and translation is many to many.

**Example:** With 100 inputs and 128 hidden units, a standard LSTM layer has 117,248 parameters and a GRU has 87,936, which is three quarters.

**Follow-ups:**

- *"When can you not use a bidirectional RNN?"* When you must predict before the whole sequence is known, such as in live forecasting or text generation.
- *"GRU or LSTM?"* Results are often close. A GRU is smaller and faster, so try both on validation if it matters.

## What is an LSTM, and what are its parts?
<!-- id: ml-lstm | related: ml-rnn-variants, ml-lstm-vs-transformer, ml-vanishing-gradient -->

A long short-term memory network is an RNN with a separate memory, the cell state $c_t$. Gates decide what to erase, what to write and what to show. Each gate is a sigmoid layer, so its values lie between 0 (block) and 1 (let through). This lets the network keep information for many more steps than a plain RNN.

| Part | Job |
| --- | --- |
| Forget gate $f_t$ | How much of the old memory to keep |
| Input gate $i_t$ | How much new content to write |
| Candidate $\tilde{c}_t$ | The new content, from a tanh layer |
| Cell state $c_t$ | The long-term memory |
| Output gate $o_t$ | How much of the memory to show |
| Hidden state $h_t$ | The output of the step |

$$c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t \qquad h_t = o_t \odot \tanh(c_t)$$

**Example:** In "The keys to the old cabinet are", the cell state can hold "plural subject" from "keys" until the verb, past the singular word "cabinet".

**Mock interview:**

**Interviewer:** Why was the LSTM invented?

**Candidate:** A plain RNN multiplies the gradient by a similar factor at every step, so it vanishes over long sequences. The LSTM adds a memory cell that can carry information across many steps.

**Interviewer:** What exactly stops the gradient from vanishing?

**Candidate:** The cell state is updated by addition. Along that path, the gradient from one step to the next is multiplied by the forget gate. If the gate is near 1, the gradient passes almost unchanged.

**Interviewer:** Name the gates.

**Candidate:** Forget, input and output. Forget decides what to keep from the old memory, input decides what to write, and output decides what to show as the hidden state.

**Interviewer:** Does it solve the problem fully?

**Candidate:** No. When the forget gate is below 1, information still fades, and gradients can still explode, so people clip them. It also reads one step at a time, so it is slow on long sequences.

## How do LSTMs and transformers differ?
<!-- id: ml-lstm-vs-transformer | related: ml-lstm, ml-rnn-variants, llm-transformer, llm-attention -->

An LSTM reads tokens in order and squeezes the past into a state of fixed size. A transformer uses attention, so every token can look directly at every other allowed token. That makes long-range links easier to learn and lets training run in parallel over the sequence. The price is that full attention compares all pairs, so its cost grows with the square of the length.

| | LSTM | Transformer |
| --- | --- | --- |
| Reads the input | One step at a time | All positions in parallel during training |
| Path between distant tokens | Through every step between them | One attention step |
| Compute for length n | Grows with n | Attention grows with n² |
| Word order | Built in | Needs position information |
| Memory when generating | Fixed-size state | Stored keys and values grow with the length |

**Example:** To link word 1 and word 500, an LSTM must carry the information through 499 steps. A transformer can link them in one layer.

**Mock interview:**

**Interviewer:** Why did transformers replace LSTMs for most language tasks?

**Candidate:** Two reasons. Attention links any two tokens directly, so long-range context is easier to learn. And training is parallel over the sequence, so GPUs are used well and we can train much larger models on more data.

**Interviewer:** So generation is parallel too?

**Candidate:** No. A standard decoder still produces one token at a time, because each token depends on the ones before it. The parallel gain is in training and in reading the prompt.

**Interviewer:** When would you still choose an LSTM?

**Candidate:** For a small model on a device, or a live stream where I process one step at a time with fixed memory. With a small dataset and no pretrained model, an LSTM can also be competitive.

**Interviewer:** Why does a transformer need position information?

**Candidate:** Attention without a mask treats its input as a set. If I shuffle the tokens, the outputs are just shuffled the same way. Position embeddings or rotary encodings tell it the order.
