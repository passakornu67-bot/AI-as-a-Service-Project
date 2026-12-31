import io
import json
import zipfile
from pathlib import Path

import joblib
import pandas as pd
from scipy.io import arff
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
FEATURES = ['Area', 'Perimeter', 'MajorAxisLength', 'MinorAxisLength', 'Eccentricity', 'Roundness']

if __name__ == '__main__':
    with zipfile.ZipFile(ROOT / 'data/dry-bean.zip') as dataset:
        contents = dataset.read('DryBeanDataset/Dry_Bean_Dataset.arff').decode('utf-8')
    array, _ = arff.loadarff(io.StringIO(contents))
    frame = pd.DataFrame(array).rename(columns={'roundness': 'Roundness'})
    x = frame[FEATURES]
    y = frame['Class'].str.decode('utf-8')
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=.2, random_state=42, stratify=y)
    model = Pipeline([('classifier', HistGradientBoostingClassifier(random_state=42, max_iter=120))])
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    examples = {}
    for index, label in enumerate(predictions):
        if label == y_test.iloc[index] and label not in examples:
            examples[label] = {k: round(float(v), 5) for k, v in x_test.iloc[index].items()}
    metadata = {
        'dataset': 'https://doi.org/10.24432/C50S4B',
        'train_rows': len(x_train),
        'test_rows': len(x_test),
        'accuracy': accuracy_score(y_test, predictions),
        'macro_f1': f1_score(y_test, predictions, average='macro'),
        'examples': examples,
    }
    (ROOT / 'artifacts').mkdir(exist_ok=True)
    (ROOT / 'artifacts/model-info.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    joblib.dump(model, ROOT / 'artifacts/beans.joblib', compress=3)
    print({k: v for k, v in metadata.items() if k != 'examples'})
