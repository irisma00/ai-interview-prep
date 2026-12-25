# Unsupervised learning and dimensionality reduction

## What is the curse of dimensionality, and how do you deal with it?
<!-- id: ml-curse-of-dimensionality | related: ml-pca, ml-regularization, ml-instance-vs-model-based -->

As the number of features grows, the space grows so fast that any fixed amount of data becomes sparse. Distances between points become similar, so "nearest" means less. Models also find more chance patterns to overfit.

Ways to deal with it:

- **Select features:** drop those that carry little signal.
- **Reduce dimensions:** PCA, an autoencoder or pretrained embeddings.
- **Regularize:** L1 or L2 penalties.
- **Use structure:** convolutions for images, for example, need far fewer parameters.
- **Collect more data:** this helps, but the need grows very fast with the number of dimensions.

**Example:** Points are spread evenly in a unit cube. To capture 1% of them in a smaller cube, its side must be 0.01 in one dimension and 0.63 in ten dimensions. The "local" neighborhood covers most of each axis.

**Follow-ups:**

- *"Which models suffer most?"* Those based on distance, such as k-nearest neighbors, k-means and kernel methods.
- *"Then why do 768-dimensional embeddings work?"* Real data lies near a much lower-dimensional surface inside that space, and training places similar items close together.

## How does principal component analysis (PCA) work?
<!-- id: ml-pca | related: ml-lda-vs-pca, ml-tsne-vs-pca, ml-feature-scaling, ml-autoencoder -->

PCA finds new axes for the data. The first axis points where the data varies most. Each next axis is at a right angle to the earlier ones and takes the most variance that is left. Keeping the first few axes gives a smaller dataset that loses the least variance of any linear projection of that size.

1. Center each feature, and scale it if the units differ.
2. Compute the covariance matrix.
3. Find its eigenvectors, which are the axes. Each eigenvalue is the variance along its axis.
4. Keep the top k axes and project the data on them.

**Example:** Two features have variances 2 and 1 and covariance 1.2. The eigenvalues are 2.8 and 0.2, so the first component alone keeps 2.8 / 3.0 = 93% of the variance.

**Mock interview:**

**Interviewer:** Explain PCA to me.

**Candidate:** It rotates the data to new axes, ordered by how much the data varies along them. I keep the first few axes and drop the rest, so I have fewer columns and most of the variation.

**Interviewer:** How do you choose the number of components?

**Candidate:** I plot the cumulative explained variance and take enough for, say, 95%. If PCA feeds a model, I choose the number by validation score.

**Interviewer:** Do you scale first?

**Candidate:** Yes, if the units differ. Otherwise a feature measured in grams gets 1,000 times the numbers it has in kilograms, and it takes over the first component.

**Interviewer:** When does PCA fail?

**Candidate:** When the structure is not linear, such as points on a spiral. It also ignores labels, so a direction with little variance can be dropped even if it separates the classes. And each component mixes all features, so it is harder to explain.

## How do LDA and PCA differ for dimensionality reduction?
<!-- id: ml-lda-vs-pca | related: ml-pca, ml-tsne-vs-pca -->

PCA is unsupervised: it keeps the directions with the most variance. Linear discriminant analysis (LDA) is supervised: it uses the labels and keeps the directions that best separate the classes. LDA looks for class means that are far apart compared with the spread inside each class.

| | PCA | LDA |
| --- | --- | --- |
| Uses labels | No | Yes |
| Goal | Keep variance | Separate classes |
| Max components | Up to the number of features | At most number of classes - 1 |
| Assumes | Linear structure | Roughly normal classes with a shared covariance |

**Example:** Two long, thin, parallel clusters lie side by side. PCA picks the long direction, where the classes overlap completely. LDA picks the short direction between them, where they separate.

**Follow-ups:**

- *"When would PCA beat LDA before a classifier?"* When there are few labeled examples per class. The class statistics LDA needs are then unreliable.
- *"Is this the same LDA as in topic modeling?"* No. That one is latent Dirichlet allocation, a model of topics in documents.

## What is t-SNE?
<!-- id: ml-tsne | related: ml-tsne-vs-pca, ml-tsne-vs-umap, ml-umap -->

t-SNE is a non-linear method that draws high-dimensional data in 2 or 3 dimensions. It turns distances into probabilities that two points are neighbors, in the original space and on the map. Then it moves the map points by gradient descent until the two sets of probabilities match (it minimizes the KL divergence). It keeps neighbors together and is used to look at data.

**Example:** Run on images of handwritten digits, t-SNE usually shows about ten separate islands, one for most digits, without seeing any label.

**Follow-ups:**

- *"What is perplexity?"* Roughly the number of neighbors each point pays attention to. Common values are 5 to 50, and it is wise to look at several.
- *"What can you not read from the plot?"* Cluster sizes and the distances between clusters. Both can be artifacts of the method, and random noise can even look clustered.
- *"Why a t-distribution on the map?"* Its heavy tails let points that are moderately far apart sit further away on the map, which avoids crowding in the middle.

## When do you use t-SNE, and when PCA?
<!-- id: ml-tsne-vs-pca | related: ml-tsne, ml-pca, ml-umap -->

Use PCA to compress data, remove noise or build features. Use t-SNE to look for clusters in a plot. PCA is a fixed linear projection that you can apply to new data. t-SNE only places the points it was given.

| | PCA | t-SNE |
| --- | --- | --- |
| Type | Linear | Non-linear |
| Keeps | Overall variance | Local neighborhoods |
| Same result every run | Yes, up to sign | No, depends on the seed and settings |
| New points | Project them directly | Standard version cannot |
| Speed | Fast | Slow on large data |

**Example:** For 50,000 vectors with 1,000 features, a common recipe is PCA down to 50 dimensions, then t-SNE down to 2 for the plot.

**Follow-ups:**

- *"Would you train a classifier on t-SNE output?"* No. It has no standard way to map new points, and it distorts distances.
- *"Why run PCA first?"* It removes noise and makes the neighbor search much faster.

## What is UMAP?
<!-- id: ml-umap | related: ml-tsne-vs-umap, ml-tsne, ml-pca -->

UMAP is a non-linear dimensionality reduction method. It builds a weighted graph that connects each point to its nearest neighbors. Then it finds a low-dimensional layout whose graph is as similar as possible, by minimizing a cross-entropy between the two graphs. See the [UMAP paper](https://arxiv.org/abs/1802.03426).

Two settings matter most:

- `n_neighbors`: small values show fine detail, large values show broader structure.
- `min_dist`: how tightly points may be packed on the map.

**Example:** For a map of 100,000 document embeddings, `n_neighbors=5` breaks the data into many small groups, while `n_neighbors=100` shows a few broad themes.

**Follow-ups:**

- *"Is UMAP only for plots?"* No. It can also reduce to 10 or 50 dimensions before clustering. Check that the clusters hold up in the original space.
- *"Can it use labels?"* Yes, it has a supervised mode that pulls points with the same label together.

## How do t-SNE and UMAP differ?
<!-- id: ml-tsne-vs-umap | related: ml-tsne, ml-umap, ml-tsne-vs-pca -->

Both keep neighbors together and are mostly used for plots. UMAP is usually faster on large data, can place new points on an existing map, and handles more than 3 output dimensions well.

| | t-SNE | UMAP |
| --- | --- | --- |
| Compares | Neighbor probabilities, with KL divergence | Neighbor graphs, with cross-entropy |
| Main setting | Perplexity | `n_neighbors` and `min_dist` |
| Usual start | Random or PCA | Spectral layout of the graph |
| New points | Not in the standard version | Yes |

**Example:** A dashboard adds new documents every day to the same map. UMAP can fit once and transform the new ones. Standard t-SNE must be run again, and the whole map moves.

**Follow-ups:**

- *"Does UMAP keep global structure better?"* It is often said to, but much of the difference comes from the starting layout. t-SNE started from PCA also keeps more of the global structure.
- *"Can you trust distances between clusters in UMAP?"* No. The same warning applies as for t-SNE.

## What is an autoencoder, and what is it used for?
<!-- id: ml-autoencoder | related: ml-pca, ml-gan, ml-encoder-decoder -->

An autoencoder is a neural network trained to output its own input. An encoder squeezes the input into a small code, and a decoder rebuilds the input from that code. Because the code is small, the network must keep what matters most.

Uses:

- Dimensionality reduction that is not limited to linear structure.
- Removing noise: train with noisy input and clean output.
- Finding anomalies: unusual inputs are rebuilt badly.
- Pretraining an encoder when labels are scarce.

**Example:** An autoencoder is trained on images of good machine parts. A cracked part gives a high reconstruction error, so it is flagged.

**Follow-ups:**

- *"How is it related to PCA?"* A linear autoencoder with squared error learns the same subspace as PCA. Non-linear layers let it follow curved structure.
- *"What is a variational autoencoder?"* Its encoder outputs a distribution, and training keeps that distribution close to a standard normal. You can then sample a code and decode it into new data.
- *"What if the code is as large as the input?"* The network can copy the input and learn nothing useful. A sparsity penalty or added noise prevents this.
