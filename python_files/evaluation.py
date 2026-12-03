import pandas as pd


#Read features_2 as the data
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
load_dotenv()
password = os.getenv("MYSQL_PASSWORD")
engine = create_engine(f"mysql+mysqlconnector://root:{password}@localhost:3306/oilers_game_outcome_predictor")
features_2 = pd.read_sql("SELECT * FROM features_2", engine)

X = features_2.drop(
    ["index", "id", "season", "date", "reg/ot", "opponent", "opponent_abbrev", "oilers_score", "opponent_score",
     "win_or_loss"],
    axis=1)
y = features_2["win_or_loss"]


#Train Test Split
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.2, random_state = 15)


#Numeric and Categorical Columns
num_cols = [
    "last_5_game_goals_mean",
    "last_2_game_goals_mean",
    "last_5_game_goals_let_in_mean",
    "last_2_game_goals_let_in_mean",
    "last_5_game_win_rate",
    "last_2_game_win_rate",
    "season_win_rate_expanding",
    "season_games_played",
    "last_5_game_goal_differential_mean",
    "last_2_game_goal_differential_mean",
    "opponent_last_5_game_goals_mean",
    "opponent_last_5_win_rate",
    "oilers_last_2_win_rate_vs_opponent",
    "oilers_last_2_goals_mean_vs_opponent",
    "oilers_last_2_goals_let_in_mean_vs_opponent",
    "oilers_last_2_goal_differential_mean_vs_opponent"
]

cat_cols = ["home_or_away"]

#Numeric and categorical pipelines

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler
from sklearn.preprocessing import OneHotEncoder

num_pipeline = Pipeline(steps=[
    ("impute", SimpleImputer(strategy="mean")),
    ("scale", MinMaxScaler(feature_range=(0, 1))),
])

cat_pipeline = Pipeline(steps=[
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
])

#Column transformer
from sklearn.compose import make_column_transformer

col_transformer = make_column_transformer(
    (num_pipeline, num_cols),
    (cat_pipeline, cat_cols)
)

#Classifier model
from sklearn.ensemble import RandomForestClassifier
rfc = RandomForestClassifier(
    n_estimators=100,
    min_samples_split=4,
    min_samples_leaf=10,
    max_features="sqrt",
    max_depth=5,
    bootstrap=True,
    random_state=42
)

#Pipeline Final
from sklearn.pipeline import make_pipeline
pipeline_final = make_pipeline(col_transformer, rfc)
pipeline_final.fit(X_train, y_train)

#Hyperparameter Tuning
param_grid = {
    "randomforestclassifier__n_estimators": [50, 100, 200, 300, 500],
    "randomforestclassifier__max_depth": [3, 5, 7, 10, 15, None],
    "randomforestclassifier__min_samples_split": [2, 4, 6, 8, 10, 15],
    "randomforestclassifier__min_samples_leaf": [1, 2, 4, 6, 8, 10, 15],
    "randomforestclassifier__max_features": ["sqrt", "log2", None],
    "randomforestclassifier__bootstrap": [True, False]
}

from sklearn.model_selection import RandomizedSearchCV
random_grid_search = RandomizedSearchCV(pipeline_final, param_grid, n_iter=50,  cv=5, scoring="accuracy", n_jobs=-1, random_state=15)
random_grid_search.fit(X_train, y_train)

print(random_grid_search.best_params_)
print(random_grid_search.best_score_)

from sklearn.metrics import classification_report
y_pred = pipeline_final.predict(X_test)
print(classification_report(y_test, y_pred))
