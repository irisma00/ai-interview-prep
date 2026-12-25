# Neural networks

## Which activation functions do you know?
<!-- id: ml-activation-functions | related: ml-relu-vs-sigmoid, ml-vanishing-gradient, ml-logistic-regression -->

An activation function adds non-linearity after each layer. Without it, any stack of linear layers equals one linear layer.

| Function | Formula | Typical use |
| --- | --- | --- |
| Sigmoid | $1 / (1 + e^{-x})$ | Output for yes or no, gates |
| Tanh | $\tanh(x)$, range -1 to 1 | Recurrent networks |
| ReLU | $\max(0, x)$ | Default for hidden layers |
| Leaky ReLU | $x$ if $x > 0$, else $0.01x$ | When ReLU units die |
| GELU | $x \, \Phi(x)$, where $\Phi$ is the normal CDF | Transformers |
| Softmax | $e^{x_i} / \sum_j e^{x_j}$ | Output for one of many classes |

**Example:** For the input -2, ReLU gives 0, leaky ReLU gives -0.02, and sigmoid gives 0.12.

**Follow-ups:**

- *"Softmax or sigmoid on the output?"* Softmax when exactly one class is right. One sigmoid per class when several labels can be right at once.
- *"What do you use for regression?"* No activation on the output layer, so it can take any value.

## Why is ReLU preferred over sigmoid in hidden layers?
<!-- id: ml-relu-vs-sigmoid | related: ml-activation-functions, ml-vanishing-gradient, ml-batch-norm -->

ReLU has a slope of 1 for every positive input, so gradients pass through many layers without shrinking. The slope of a sigmoid is at most 0.25 and close to 0 for large positive or negative inputs. ReLU is also cheaper to compute, and it outputs exact zeros, which makes activations sparse.

**Example:** At an input of 10, the slope of ReLU is 1. The slope of the sigmoid is about 0.000045, so almost no learning signal gets through.

**Follow-ups:**

- *"What is a dead ReLU?"* A unit whose input is negative for every example. Its output and gradient are always 0, so it stops learning. A lower learning rate, careful initialization or leaky ReLU helps.
- *"Where is sigmoid still right?"* On the output for a yes or no probability, and in the gates of an LSTM.

## What is the vanishing gradient problem?
<!-- id: ml-vanishing-gradient | related: ml-relu-vs-sigmoid, ml-residual-networks, ml-lstm, ml-batch-norm -->

Backpropagation multiplies one factor per layer. If most factors are smaller than 1, the product shrinks toward 0, so the early layers barely learn. In a recurrent network the same happens over time steps, so it forgets the distant past. If the factors are larger than 1, gradients explode instead.

**Example:** The best possible slope of a sigmoid is 0.25. Through 10 sigmoid layers, the slopes alone scale the gradient by at most $0.25^{10}$, about 0.00000095.

**Mock interview:**

**Interviewer:** You add layers to a network and it trains worse. What might be happening?

**Candidate:** The gradients may be vanishing. Each layer multiplies the gradient by a factor, and if those are below 1, almost nothing reaches the first layers.

**Interviewer:** How would you check?

**Candidate:** I log the gradient norm of each layer. If the first layers are thousands of times smaller than the last ones, that is the cause.

**Interviewer:** How do you fix it?

**Candidate:** I use ReLU or GELU instead of sigmoid, an initialization that matches it, normalization layers, and residual connections. For sequences I use an LSTM or a transformer instead of a plain RNN.

**Interviewer:** And if the gradients explode?

**Candidate:** I clip the gradient norm and lower the learning rate.

## What is batch normalization, and why does it help?
<!-- id: ml-batch-norm | related: ml-feature-scaling, ml-vanishing-gradient, ml-dropout -->

Batch normalization standardizes each channel with the mean and variance of the current mini-batch. It then applies a learned scale and shift. Networks with it train faster, accept higher learning rates and depend less on initialization.

$$\hat{x} = \frac{x - \mu_B}{\sqrt{\sigma_B^2 + \epsilon}} \qquad y = \gamma \hat{x} + \beta$$

Why it works is still discussed. The [original paper](https://arxiv.org/abs/1502.03167) says it keeps the distribution of each layer's inputs stable. [Later work](https://arxiv.org/abs/1805.11604) argues that it mainly makes the loss surface smoother.

**Example:** A channel has values 2, 4, 6, 8 in a batch. The mean is 5 and the variance is 5, so the normalized values are about -1.34, -0.45, 0.45 and 1.34.

**Follow-ups:**

- *"What changes at test time?"* It uses running averages of mean and variance from training, so one prediction does not depend on the other items in the batch. Forgetting to switch to evaluation mode is a common bug.
- *"When does it work badly?"* With very small batches, because the statistics are noisy. Group norm or layer norm do not depend on the batch.
- *"What do transformers use?"* Layer norm or a variant, which normalizes over the features of each token.

## What is dropout?
<!-- id: ml-dropout | related: ml-reduce-overfitting, ml-regularization, ml-batch-norm -->

Dropout sets a random share $p$ of the activations to zero at each training step. The network cannot rely on any single unit, so it learns more robust features and overfits less. It can be seen as training many smaller networks that share weights. At test time nothing is dropped.

**Example:** With $p = 0.5$, activations `[2, 4, 6, 8]` might become `[4, 0, 0, 16]`. The kept values are divided by $1 - p$, so the expected sum stays the same.

**Follow-ups:**

- *"Why divide by 1 - p?"* So that the next layer sees the same average input in training and at test time. This version is called inverted dropout.
- *"What value do you use?"* Often 0.1 to 0.5. More for large dense layers, less for convolutions. Tune it on validation.
- *"Training loss is higher than validation loss. Is that a bug?"* Not always. Dropout is on during training and off during validation, so this can happen.

## Why were residual networks important?
<!-- id: ml-residual-networks | related: ml-vanishing-gradient, ml-batch-norm, ml-small-kernels -->

A residual block adds its input to its output: $y = x + F(x)$. The layers only have to learn the change $F(x)$. If no change is needed, they can push $F$ toward zero, which is easy. The shortcut also gives gradients a direct path back to early layers. This made networks with more than 100 layers trainable.

**Example:** The [ResNet paper](https://arxiv.org/abs/1512.03385) shows that a plain 56-layer network had higher training error than a plain 20-layer one. So the problem was optimization and not overfitting. With shortcuts, the deeper networks did better.

**Follow-ups:**

- *"How does the shortcut help gradients?"* The derivative of $x + F(x)$ is $1 + F'(x)$. The 1 keeps the signal alive even when $F'(x)$ is small.
- *"What if the shapes of x and F(x) differ?"* Use a 1x1 convolution, with a stride if needed, on the shortcut.
- *"Where else are they used?"* In every transformer block, around the attention and feed-forward parts.

## What are the parts of a GAN, and how is it trained?
<!-- id: ml-gan | related: ml-generative-vs-discriminative, ml-autoencoder, ml-loss-functions -->

A generative adversarial network ([paper](https://arxiv.org/abs/1406.2661)) has two networks. The generator turns random noise into fake samples. The discriminator sees real and fake samples and predicts which is which. They train in turns: the discriminator learns to spot fakes, and the generator learns to fool it.

**Example:** For faces, the generator maps a vector of 100 random numbers to an image. At first the images are noise. As the discriminator improves, the generator must produce more realistic faces.

**Follow-ups:**

- *"What is mode collapse?"* The generator finds a few outputs that fool the discriminator and produces only those, so variety is lost.
- *"Why is training unstable?"* The two networks chase a moving target. If the discriminator gets too strong, the generator receives little useful gradient. The Wasserstein loss and gradient penalties help.
- *"How do diffusion models compare?"* They train with a simple denoising loss, which is more stable and covers more variety. They need many steps to make one sample, while a GAN needs one.
