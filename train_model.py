import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

# -----------------------
# LOAD DATASETS
# -----------------------

email_df = pd.read_csv("email.csv")
sms_df = pd.read_csv("spam.csv", encoding='latin-1')

# -----------------------
# CLEAN EMAIL DATA
# -----------------------

email_df = email_df[['Category', 'Message']]
email_df.columns = ['label', 'message']
email_df = email_df.dropna()

# -----------------------
# CLEAN SMS DATA
# -----------------------

sms_df = sms_df[['v1', 'v2']]
sms_df.columns = ['label', 'message']
sms_df = sms_df.dropna()

# -----------------------
# COMBINE DATASETS
# -----------------------

data = pd.concat([email_df, sms_df], ignore_index=True)

# -----------------------
# CLEAN LABELS (VERY IMPORTANT)
# -----------------------

# Convert to string
data['label'] = data['label'].astype(str)

# Clean text
data['label'] = data['label'].str.strip().str.lower()

# Debug: see unique values
print("Unique labels BEFORE cleaning:", data['label'].unique())

# Keep only valid labels
data = data[data['label'].isin(['ham', 'spam'])]

# Convert labels
data['label'] = data['label'].map({'ham': 0, 'spam': 1})

# Final safety check
data = data.dropna(subset=['label'])

# Debug check
print("NaN in label AFTER cleaning:", data['label'].isnull().sum())
print("Unique labels AFTER cleaning:", data['label'].unique())

# -----------------------
# FINAL SAFETY CHECK
# -----------------------

# Remove any remaining NaN
data = data.dropna(subset=['message', 'label'])

# -----------------------
# TRAIN MODEL
# -----------------------

X = data['message']
y = data['label']

# Debug check (optional)
print("NaN in y:", y.isnull().sum())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('nb', MultinomialNB())
])

model.fit(X_train, y_train)

# -----------------------
# SAVE MODEL
# -----------------------

pickle.dump(model, open("spam_model.pkl", "wb"))

print("✅ Model trained and saved successfully!")