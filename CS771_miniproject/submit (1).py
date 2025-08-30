import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from scipy.linalg import khatri_rao

# You are allowed to import any submodules of sklearn that learn linear models e.g. sklearn.svm etc
# You are not allowed to use other libraries such as keras, tensorflow etc
# You are not allowed to use any scipy routine other than khatri_rao

# SUBMIT YOUR CODE AS A SINGLE PYTHON (.PY) FILE INSIDE A ZIP ARCHIVE
# THE NAME OF THE PYTHON FILE MUST BE submit.py

# DO NOT CHANGE THE NAME OF THE METHODS my_fit, my_map, my_decode etc BELOW
# THESE WILL BE INVOKED BY THE EVALUATION SCRIPT. CHANGING THESE NAMES WILL CAUSE EVALUATION FAILURE

# You may define any new functions, variables, classes here
# For example, functions to calculate next coordinate or step length

################################
# Non Editable Region Starting #
################################
def my_fit(X_train, y_train):
################################
#  Non Editable Region Ending  #
################################
    """
    Trains a logistic regression model with validation-based hyperparameter tuning.
    Returns weight vector w and bias b.
    """
    mapped_train_x = my_map(X_train)

    C_values = [0.01, 0.1, 1, 10, 100]
    penalty_values = ['l1', 'l2']
    solver_values = ['liblinear']

    best_acc = 0
    best_model = None

    X_train_inner, X_val, y_train_inner, y_val = train_test_split(
        mapped_train_x, y_train, test_size=0.2, random_state=42
    )

    for C in C_values:
        for penalty in penalty_values:
            for solver in solver_values:
                if penalty == 'elasticnet' and solver != 'saga':
                    continue
                if penalty == 'l1' and solver not in ['liblinear', 'saga']:
                    continue

                try:
                    model = LogisticRegression(
                        C=C,
                        penalty=penalty,
                        solver=solver,
                        max_iter=1000,
                        tol=1e-4
                    )
                    model.fit(X_train_inner, y_train_inner)
                    val_acc = model.score(X_val, y_val)

                    if val_acc > best_acc:
                        best_acc = val_acc
                        best_model = model
                except Exception:
                    continue

    w = best_model.coef_[0]
    b = best_model.intercept_[0]
    return w, b


################################
# Non Editable Region Starting #
################################
def my_map(X):
################################
#  Non Editable Region Ending  #
################################
    """
    Map 8-bit challenge to 44-dimensional feature vector:
    8 linear terms + 36 symmetric quadratic terms (i <= j).
    
    Args:
        X (np.ndarray): N x 8 binary array

    Returns:
        X_mapped (np.ndarray): N x 44 array
    """
    N, k = X.shape  # N samples, k features (k=8 for 8-bit input)

    num_quad = k * (k + 1) // 2  
    feat = np.empty((N, k + num_quad), dtype=float)  # Feature matrix

    # Linear terms
    feat[:, :k] = X  

    # Quadratic terms
    col = k  
    for i in range(k):
        for j in range(i, k):  
            feat[:, col] = X[:, i] * X[:, j]  
            col += 1  

    return feat

################################
# Non Editable Region Starting #
################################
def my_decode(model):
################################
#  Non Editable Region Ending  #
################################

    """
    Given a 65-dimensional linear model (w0,...,w63,b), reconstruct
    4 non-negative delay vectors: p, q, r, s (each of size 64)
    """
    w = model[:64]
    b = model[64]

    alpha = np.zeros(64)
    beta = np.zeros(64)

    # Step 1: Reconstruct alpha and beta
    alpha[0] = w[0]
    for i in range(1, 64):
        alpha[i] = w[i] - beta[i - 1]
        beta[i - 1] = w[i] - alpha[i]
    beta[63] = b

    # Step 2: Compute delay differences
    d = alpha + beta  # p - q
    e = alpha - beta  # r - s

    # Step 3: Recover non-negative delays
    p = np.where(d >= 0, d, 0)
    q = np.where(d >= 0, 0, -d)
    r = np.where(e >= 0, e, 0)
    s = np.where(e >= 0, 0, -e)

    return p, q, r, s
