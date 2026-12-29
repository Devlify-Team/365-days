# Multiclass classification strategies

- **Day:** 041
- **Month:** 2 — Classical ML Projects
- **Category:** Classification
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `multiclass-classification-strategies`

A dependency-free comparison of two ways to extend a binary classifier to multiple classes. The project trains small linear perceptrons using one-vs-rest (OVR) and one-vs-one (OVO) decompositions.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/train.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

OVR fits one binary model per class, separating that class from all remaining examples. It predicts the class with the largest signed margin. OVO fits one model for each class pair, then predicts by pairwise voting; normalized margins break ties. For `k` classes, OVR trains `k` models while OVO trains `k(k−1)/2` models. OVR uses fewer models as class count grows; OVO trains each pair on fewer examples but needs a voting rule.

Both strategies use an online linear perceptron as the binary learner so the decomposition behavior stays visible. The perceptron may not converge on non-separable data, and raw OVR margins are not calibrated probabilities. The implementation handles finite numeric features and hashable labels; it does not include automatic scaling, probability calibration, or advanced multiclass solvers. For established implementations, see [scikit-learn's multiclass guide](https://scikit-learn.org/stable/modules/multiclass.html).
