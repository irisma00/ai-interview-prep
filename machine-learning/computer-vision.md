# Computer vision

## How does a convolution layer work, and what sets its output shape?
<!-- id: ml-convolution | related: ml-conv-vs-fc, ml-small-kernels, ml-code-receptive-field -->

A small filter slides over the image. At each position it multiplies its weights with the pixels below it and adds the results to give one output number. Each filter covers all input channels, so a 5x5 filter has shape 5x5x1 on a grayscale image and 5x5x3 on an RGB image. The number of output channels is the number of filters. It does not depend on the number of input channels.

For input size n, kernel k, padding p and stride s, the output size is:

$$\left\lfloor \frac{n + 2p - k}{s} \right\rfloor + 1$$

**Example:** A 32x32x3 image goes through 16 filters of size 5x5, with stride 1 and no padding. The output is 28x28x16. The layer has 16 × (5 × 5 × 3 + 1) = 1,216 parameters, bias included.

**Mock interview:**

**Interviewer:** What changes when the input is RGB instead of grayscale?

**Candidate:** Each filter gets a depth of 3 instead of 1. It sums over the three channels, so one filter still gives one output map.

**Interviewer:** How do you keep the output the same size as the input?

**Candidate:** With stride 1 and an odd kernel, I pad by (k - 1) / 2 on each side. For a 3x3 kernel that is 1 pixel.

**Interviewer:** What does a 1x1 convolution do?

**Candidate:** It mixes the channels at each pixel without looking at neighbors. It is a cheap way to change the number of channels.

**Interviewer:** Is it really a convolution in the mathematical sense?

**Candidate:** Most libraries compute cross-correlation, because they do not flip the kernel. The weights are learned, so it makes no difference.

## Why use convolutions for images instead of fully connected layers?
<!-- id: ml-conv-vs-fc | related: ml-convolution, ml-translation-invariance -->

Convolutions use two facts about images. Nearby pixels belong together, so each output looks only at a small window. A useful pattern can appear anywhere, so the same weights are shared across all positions. This needs far fewer parameters, keeps the spatial layout and overfits less.

**Example:** Take a 224x224x3 image. A fully connected layer with 1,000 units needs about 150.5 million weights. A convolution layer with 64 filters of size 3x3 needs 1,792 parameters.

**Follow-ups:**

- *"When is weight sharing a bad fit?"* When position has a fixed meaning, such as aligned face photos where the eyes are always in the same place, or tables whose columns have no spatial order.
- *"Do vision transformers use convolutions?"* Mostly no. They split the image into patches and use attention. They have fewer built-in assumptions, so they usually need more data or pretraining.

## Are CNNs translation invariant?
<!-- id: ml-translation-invariance | related: ml-max-pooling, ml-conv-vs-fc, ml-data-augmentation -->

Only roughly. Two properties are often mixed up:

- **Equivariance:** if the object moves, the feature map moves in the same way. Convolution has this, because the same filter is used everywhere.
- **Invariance:** if the object moves, the output stays the same. Pooling adds this for small shifts, and global pooling at the end adds much more.

Striding and edge effects break both properties a little, so a shift of one pixel can still change a prediction.

**Example:** A cat moves 20 pixels to the right. The "cat ear" activation also moves to the right in the feature map. Global average pooling then removes the position, so the class score stays about the same.

**Follow-ups:**

- *"Are CNNs invariant to rotation and scale?"* No. Augmentation with rotated and resized images is the usual way to teach this.
- *"Which tasks need equivariance and not invariance?"* Detection and segmentation, because the answer includes the position.

## Why do classification CNNs use max pooling?
<!-- id: ml-max-pooling | related: ml-translation-invariance, ml-convolution, ml-encoder-decoder -->

Max pooling keeps the largest value in each small window. It shrinks the feature map, so later layers cost less and see a larger part of the image. It also keeps the strongest response while ignoring small shifts. It has no parameters.

**Example:** 2x2 max pooling with stride 2 turns the block `[[1, 3], [2, 9]]` into 9. A 28x28 map becomes 14x14, a quarter of the values.

**Follow-ups:**

- *"Max or average pooling?"* Max asks if a feature is present. Average asks how strong it is overall. Global average pooling is common just before the classifier.
- *"What replaces pooling in many newer networks?"* Convolutions with stride 2, which shrink the map with learned weights.
- *"What is the drawback?"* Exact position is lost, which hurts segmentation.

## Why use many 3x3 kernels instead of a few large ones?
<!-- id: ml-small-kernels | related: ml-convolution, ml-code-receptive-field, ml-residual-networks -->

A stack of small kernels sees the same area with fewer weights and more non-linear steps. Two 3x3 layers cover 5x5, and three cover 7x7. The [VGG paper](https://arxiv.org/abs/1409.1556) made this design popular.

**Example:** With C input and output channels and no bias, three 3x3 layers have 3 × 9C² = 27C² weights. One 7x7 layer has 49C². The stack uses 45% fewer weights and has three activations instead of one.

**Follow-ups:**

- *"Does the stack use less memory?"* Not always. Each extra layer stores activations for backpropagation.
- *"Are large kernels ever used?"* Yes. Many networks start with a 7x7 layer, and some newer designs use large depthwise kernels, which are cheap because each one works on a single channel.

## Why do segmentation networks use an encoder and a decoder?
<!-- id: ml-encoder-decoder | related: ml-max-pooling, ml-autoencoder, ml-rcnn -->

Segmentation gives a class to every pixel, so it needs both meaning and exact position. The encoder shrinks the image step by step and learns what is present, with a wide view and low cost. The decoder scales the features back up to full size to say where it is. Skip connections pass fine detail from the encoder to the decoder.

**Example:** [U-Net](https://arxiv.org/abs/1505.04597) joins each encoder feature map to the decoder level with the same number of channels. The original network uses convolutions without padding, which lose border pixels, so the encoder map is larger. It is cropped before it is copied: at the deepest skip, from 64x64 to 56x56. Many later versions pad the convolutions, so no crop is needed. Without these copies, the borders of objects come out blurry.

**Follow-ups:**

- *"How does the decoder scale up?"* With interpolation followed by a convolution, or with a transposed convolution. The second can leave checkerboard patterns.
- *"Is there another way?"* Dilated convolutions widen the view without shrinking the map, but they need more memory.
- *"Which loss do you use?"* Cross-entropy per pixel. If the object is tiny, add Dice loss, which measures overlap.

## How do R-CNN detectors work?
<!-- id: ml-rcnn | related: ml-encoder-decoder, ml-code-nms, ml-convolution -->

R-CNN stands for "regions with CNN features". It finds objects in two stages: propose regions that may hold an object, then classify each region and refine its box. Each later version removed the slowest part of the one before.

| Model | What changed |
| --- | --- |
| [R-CNN](https://arxiv.org/abs/1311.2524) | About 2,000 proposals from a separate algorithm, and one CNN pass for each |
| [Fast R-CNN](https://arxiv.org/abs/1504.08083) | One CNN pass per image, then features are cut out for each region (RoI pooling) |
| [Faster R-CNN](https://arxiv.org/abs/1506.01497) | A small network inside the model proposes the regions |
| [Mask R-CNN](https://arxiv.org/abs/1703.06870) | Adds a pixel mask for each object |

**Example:** For a street photo, the first stage may propose 300 boxes. The second stage labels them "car", "person" or "background", shifts the edges, and non-maximum suppression removes duplicates.

**Follow-ups:**

- *"How do one-stage detectors differ?"* YOLO and SSD predict boxes and classes in one pass, without a proposal stage. They are usually faster, and early versions were weaker on small objects.
- *"How is detection scored?"* With mean average precision (mAP). A box counts as correct if its overlap with the true box (IoU) passes a threshold such as 0.5.
- *"Is R-CNN a recurrent network?"* No. The R stands for region.

## How do you fit a plane to noisy points that contain outliers?
<!-- id: ml-ransac | related: ml-image-registration, ml-3d-reconstruction, stat-linear-regression -->

Use RANSAC (random sample consensus). A least squares fit uses every point, so a few bad ones can tilt the plane. RANSAC fits many planes to tiny random samples and keeps the one that most points agree with.

1. Pick 3 random points and compute their plane.
2. Count the points closer to the plane than a threshold. These are the inliers.
3. Repeat, and keep the plane with the most inliers.
4. Refit with least squares on those inliers only.

To see at least one clean sample with probability $p$, when a share $w$ of the points are inliers:

$$N = \frac{\log(1 - p)}{\log(1 - w^3)}$$

**Example:** With 70% inliers and $p = 0.99$, N is 11 tries. With 50% inliers it is 35.

**Follow-ups:**

- *"How do you set the threshold?"* From the sensor noise. About 2 to 3 standard deviations of the noise is a common choice.
- *"What is the alternative?"* A robust loss such as Huber, which works when outliers are few and not extreme.
- *"What if there are several planes?"* Find one, remove its inliers, and run again.

## How does content-based image retrieval work?
<!-- id: ml-image-retrieval | related: ml-image-registration, ml-curse-of-dimensionality, ml-instance-vs-model-based -->

It searches images by what they show and not by tags or file names. Each image becomes a feature vector. The query image gets a vector in the same way, and the system returns the images with the nearest vectors.

1. **Describe:** a CNN or vision transformer embedding. Older systems used local descriptors such as SIFT, grouped into "visual words".
2. **Index:** store the vectors in an approximate nearest neighbor index.
3. **Search:** embed the query and get the top matches.
4. **Re-rank:** check the best matches more carefully, for example with matching keypoints.

**Example:** A shopper uploads a photo of a chair. The system embeds it, finds the 100 nearest catalog images by cosine similarity, and shows the best 10.

**Follow-ups:**

- *"How do you train the embedding?"* With a contrastive or triplet loss that pulls images of the same item together and pushes others apart.
- *"How do you evaluate it?"* With recall at k and mean average precision on queries with known matches.

## What is image registration, and how do sparse and dense optical flow differ?
<!-- id: ml-image-registration | related: ml-ransac, ml-3d-reconstruction, ml-image-retrieval -->

Registration aligns two images of the same scene so that matching points have the same coordinates. The feature-based way is:

1. Find keypoints in both images and describe them (SIFT, ORB or a learned method).
2. Match the descriptors.
3. Estimate the transform with RANSAC, which ignores wrong matches.
4. Warp one image onto the other.

Optical flow estimates how pixels move between two frames, usually assuming that a point keeps its brightness and moves only a little.

| | Sparse flow | Dense flow |
| --- | --- | --- |
| Tracks | Selected corners | Every pixel |
| Classic method | Lucas-Kanade | Horn-Schunck, Farnebäck |
| Cost | Low | High |
| Use | Tracking, video stabilization | Motion segmentation, frame interpolation |

**Example:** To build a panorama, match keypoints in two overlapping photos, estimate a homography and blend the warped images. A homography has 8 degrees of freedom, so it needs at least 4 point pairs.

**Follow-ups:**

- *"What is the aperture problem?"* In a small window on a straight edge, you see only the motion across the edge. That is why sparse methods track corners.
- *"How do you handle large motion?"* Use an image pyramid: estimate on a small version first, then refine at higher resolution.
- *"When is a homography not enough?"* When the scene has depth and the camera moves sideways. Near and far points then shift by different amounts.

## How would you build a 3D model of an object from color and depth images?
<!-- id: ml-3d-reconstruction | related: ml-ransac, ml-image-registration -->

The main work is to put all views in one coordinate system and then merge them.

1. **Calibrate:** find the camera intrinsics and the transform between the color and depth sensors.
2. **Clean:** remove depth noise, and remove the background, for example by fitting the table plane with RANSAC.
3. **Make point clouds:** turn each depth pixel into a 3D point.
4. **Align neighbors:** get a rough pose from matching features, then refine it with ICP (iterative closest point).
5. **Align globally:** small errors add up around the object. Optimize all poses together so that the last view meets the first.
6. **Merge:** fuse the depth maps into a volume of signed distances (TSDF).
7. **Extract and color:** get a mesh with marching cubes and project the color images on it.

For a depth pixel $(u, v)$ with depth $z$, focal lengths $f_x, f_y$ and image center $(c_x, c_y)$:

$$X = \frac{(u - c_x)\,z}{f_x} \qquad Y = \frac{(v - c_y)\,z}{f_y} \qquad Z = z$$

**Example:** With $f_x = 500$, $c_x = 320$, a pixel at $u = 420$ and a depth of 2 m, X is 100 × 2 / 500 = 0.4 m.

**Follow-ups:**

- *"How does ICP work?"* It pairs each point with its closest point in the other cloud, solves for the best rigid motion, and repeats. It needs a good starting pose or it ends in a wrong local minimum.
- *"What if the object is shiny or transparent?"* Depth sensors fail on such surfaces. Rely more on the color images, or coat the surface with matte spray if allowed.
- *"What if you have no depth sensor?"* Use structure from motion to get the camera poses and multi-view stereo for dense points. The scale is then unknown unless you have a reference length.
