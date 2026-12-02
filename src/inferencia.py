from pathlib import Path
from datetime import datetime
import json, math
import pandas as pd
import mlflow.sklearn

class InferenceService:
    def __init__(self, model_dir):
        path=Path(model_dir)
        self.contract=json.loads((path/'inference_contract.json').read_text(encoding='utf-8'))
        self.metadata=json.loads((path/'metadata.json').read_text(encoding='utf-8'))
        for key in ('model_id','run_id'):
            if self.contract[key] != self.metadata[key]: raise RuntimeError(f'Identidade divergente: {key}')
        self.model=mlflow.sklearn.load_model(str(path))
        if list(self.model.feature_names_in_) != self.contract['features']: raise RuntimeError('Atributos divergentes')
        self.positive=list(self.model.classes_).index(self.contract['positive_class'])
    def features(self, data):
        c=self.contract
        a,b,e=[datetime.fromisoformat(data[k]) for k in ('accept_time','time_window_start','time_window_end')]
        if any(x.tzinfo is not None for x in (a,b,e)): raise ValueError('Use horário local sem offset')
        if e<b or (e==b and not c['allow_zero_window']): raise ValueError('Janela inválida')
        if set(data) != set(c['input_fields']): raise ValueError('Campos de entrada inválidos')
        if any(type(data[k]) not in (int,float) for k in ('lng','lat')): raise ValueError('Tipo de coordenada inválido')
        lng,lat=float(data['lng']),float(data['lat'])
        if not (-180<=lng<=180 and -90<=lat<=90): raise ValueError('Coordenadas inválidas')
        def hour(x):
            return x.hour if c['hour_mode']=='integer' else x.hour+x.minute/60+x.second/3600+x.microsecond/3.6e9
        row={'lng':lng,'lat':lat,'janela_min':(e-b).total_seconds()/60,
             'aceite_ate_inicio_janela_min':c['start_sign']*(b-a).total_seconds()/60,
             'aceite_ate_fim_janela_min':c['end_sign']*(e-a).total_seconds()/60,
             'hora_aceite':hour(a),'hora_inicio_janela':hour(b),'hora_fim_janela':hour(e)}
        for k,t in c['category_types'].items():
            val=data[k]
            if type(val) is not {'str':str,'int':int,'float':float}[t]: raise ValueError(f'Tipo inválido: {k}')
            if isinstance(val,float) and not math.isfinite(val): raise ValueError(f'Categoria inválida: {k}')
            row[k]=val
        if a>e: return None
        return pd.DataFrame([row],columns=c['features'])
    def predict(self,data):
        x=self.features(data)
        out={'eligible':x is not None,'model_id':self.metadata['model_id']}
        if x is None: return dict(out,risk_score=None,reason='accept_after_window')
        score=float(self.model.predict_proba(x)[0,self.positive])
        if not math.isfinite(score) or not 0 <= score <= 1: raise RuntimeError('Score inválido do modelo')
        return dict(out,risk_score=score,reason=None)
