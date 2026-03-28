import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# 1. Load the dataset
# Ensure ad_logs.csv exists in the current directory
df = pd.read_csv('ad_logs.csv')

# 2. Features and Target
X = df.drop('click', axis=1)  # Features (everything except 'click')
y = df['click']               # Target (the 'click' column)

# 3. Categorical Columns to Preprocess
categorical_cols = ['site_category', 'device_type', 'ad_position', 'user_region']

# 4. Define Preprocessing: One-Hot Encoder for categorical columns
# handle_unknown='ignore' ensures new categories in test data don't break the model
preprocessor = ColumnTransformer(
    transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_cols)
    ]
)

# 5. Build the Pipeline: Preprocessor + Logistic Regression model
# LogisticRegression(max_iter=1000) for better convergence
model_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', LogisticRegression(max_iter=1000))
])

# 6. Split data into Training and Testing sets (80% Train, 20% Test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 7. Train the Model
model_pipeline.fit(X_train, y_train)
print("Model training complete!")

# 8. Output Prediction Probabilities
# predict_proba returns [prob_0, prob_1]. We usually want probability of click (prob_1).
probabilities = model_pipeline.predict_proba(X_test)
print("\nPrediction Probabilities for the first 5 test samples (Click=1):")
for i, prob in enumerate(probabilities[:5]):
    print(f"Sample {i+1}: {prob[1]:.4f}")

# 9. Save the trained model using pickle
with open('model.pkl', 'wb') as f:
    pickle.dump(model_pipeline, f)

print("\nModel saved successfully as 'model.pkl'!")
