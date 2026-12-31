# RecycLens AI — Machine Learning & Computer Vision Pipeline

## 1. Classification Engine (`ml_engine/classification/`)
- **Preprocessing (`preprocessing.py`)**: EXIF-safe load, format/size/dimension validation, center square crop, resize to 128×128 (descriptors) and 32×32 (CNN), CLAHE lighting normalization in LAB space, Laplacian sharpness & brightness diagnostics.
- **Augmentation (`augmentation.py`)**: Applied *strictly to training splits* (flips, ±18° rotation, random crop/resize, brightness/contrast jitter, hue jitter, Gaussian noise).
- **Pure NumPy CNN (`numpy_cnn.py`)**: Genuine im2col `Conv2D -> ReLU -> MaxPool2x2 -> Conv2D -> ReLU -> MaxPool2x2 -> SpatialPyramidPool2x2 -> Dense -> ReLU -> Dense -> Softmax` trained with mini-batch Adam optimizer and cross-entropy backpropagation.
- **Visual Feature Extractor (`feature_extractor.py`)**: Multi-space RGB/HSV histograms, RGB/HSV/LAB moments, vectorized 8-neighbor LBP texture histogram, Sobel gradient orientation & Canny/Laplacian edge stats, radial FFT energy bands, and copper/kraft/PCB hue masks.
- **Hybrid Soft-Voting Ensemble (`train.py`)**: Blends CNN probabilities (`0.25`) + Random Forest (`0.40`) + Extra Trees (`0.35`) over concatenated visual descriptors and learned CNN embeddings.
- **Deep Learning Extensibility (`model.py`)**: Provides ready-to-train PyTorch and TensorFlow/Keras CNN definitions that automatically activate when installed locally.

## 2. Quality Assessment (`ml_engine/quality/`)
- Produces a 0–100 score mapped to `Premium` (85–100), `Good` (70–84), `Average` (50–69), `Low` (25–49), and `Rejected` (0–24).
- Strictly separates OpenCV visual screening cues from user-provided / physically measured inputs.

## 3. Regression Value Estimation (`ml_engine/regression/`)
Compares all 5 algorithms via 5-fold cross-validation + held-out test split:
1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor
4. Gradient Boosting Regressor
5. XGBoost Regressor

Evaluates MAE, MSE, RMSE, R², and CV R² mean/std, selecting the best validated model transparently.
