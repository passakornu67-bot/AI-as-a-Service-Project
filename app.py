import json
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parent
ARTIFACT = ROOT / 'artifacts/beans.joblib'
app = FastAPI(title='BeanCheck API', version='1.0', docs_url=None, redoc_url=None)
app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')
model = joblib.load(ARTIFACT)
metadata = json.loads((ROOT / 'artifacts/model-info.json').read_text(encoding='utf-8'))

class Bean(BaseModel):
    model_config = ConfigDict(extra='forbid', json_schema_extra={'examples': [metadata['examples']['DERMASON']]})
    Area: float = Field(gt=0, allow_inf_nan=False)
    Perimeter: float = Field(gt=0, allow_inf_nan=False)
    MajorAxisLength: float = Field(gt=0, allow_inf_nan=False)
    MinorAxisLength: float = Field(gt=0, allow_inf_nan=False)
    Eccentricity: float = Field(ge=0, le=1, allow_inf_nan=False)
    Roundness: float = Field(gt=0, le=1, allow_inf_nan=False)

class Batch(BaseModel):
    beans: list[Bean] = Field(min_length=1, max_length=100)

class Prediction(BaseModel):
    variety: str
    confidence: float

def classify(beans: list[Bean]) -> list[Prediction]:
    frame = pd.DataFrame([bean.model_dump() for bean in beans], columns=model.feature_names_in_)
    probabilities = model.predict_proba(frame)
    return [
        Prediction(variety=str(model.classes_[row.argmax()]), confidence=round(float(row.max()), 6))
        for row in probabilities
    ]

@app.get('/', include_in_schema=False)
@app.get('/batch', include_in_schema=False)
def website():
    return FileResponse(ROOT / 'static/index.html')

@app.get('/docs', include_in_schema=False)
def docs():
    return get_swagger_ui_html(
        openapi_url='/openapi.json', title='BeanCheck API',
        swagger_js_url='/static/swagger-ui-bundle.js', swagger_css_url='/static/swagger-ui.css',
        swagger_favicon_url='data:,',
    )

@app.post('/predict', response_model=Prediction)
def predict(bean: Bean):
    return classify([bean])[0]

@app.post('/predict/batch', response_model=list[Prediction])
def predict_batch(batch: Batch):
    return classify(batch.beans)

@app.get('/model')
def model_information():
    return metadata
