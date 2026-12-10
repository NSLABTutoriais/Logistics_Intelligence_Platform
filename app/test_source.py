from pathlib import Path
import json, hashlib, math
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
FIELDS = ['region_id','aoi_type','courier_id','lng','lat','accept_time','time_window_start','time_window_end']
def load_population():
    meta = json.loads((ROOT/'models/random_forest_d/validation_metadata.json').read_text(encoding='utf-8'))
    paths = {}
    for name in ('silver','particoes'):
        ref = meta['fontes'][name]
        path = ROOT / ref['arquivo']
        with path.open('rb') as f:
            digest = hashlib.file_digest(f,'sha256').hexdigest()
        if digest != ref['sha256']:
            raise ValueError(f'Hash divergente: {name}')
        paths[name] = path
    parts = pd.read_parquet(paths['particoes'])
    expected = {'treino':996936,'validacao':213629,'teste':213630}
    if not parts.indice_silver.is_unique or parts.groupby('particao').size().to_dict() != expected:
        raise ValueError('Partições divergentes')
    for label, count in expected.items():
        order = parts.loc[parts.particao.eq(label), "ordem"].sort_values()
        if order.tolist() != list(range(count)):
            raise ValueError(f"Ordem divergente: {label}")
    test = parts.loc[parts.particao.eq('teste')].sort_values('ordem')
    if test.ordem.tolist() != list(range(expected['teste'])):
        raise ValueError('Ordem de teste divergente')
    silver = pd.read_parquet(paths['silver'], columns=['order_id',*FIELDS])
    if not silver.index.is_unique or not parts.indice_silver.isin(silver.index).all():
        raise ValueError('Índices Silver inválidos')
    if len(silver) != 1424406:
        raise ValueError("Contagem Silver divergente")
    eligible = silver.index[silver.accept_time <= silver.time_window_end]
    registered = pd.Index(parts.indice_silver)
    if len(eligible) != len(registered) or not eligible.difference(registered).empty or not registered.difference(eligible).empty:
        raise ValueError("População elegível não corresponde ao split original")
    idx = pd.Index(test.indice_silver.to_numpy())
    population = silver.loc[idx].copy()
    if not population.index.equals(idx) or population.isna().any().any():
        raise ValueError('População inválida')
    if not (population.accept_time <= population.time_window_end).all():
        raise ValueError('Elegibilidade divergente')
    return population

def sample_collection(population):
    row = population.sample(n=1).iloc[0]
    for k in ("region_id", "aoi_type", "courier_id"):
        if isinstance(row[k], bool) or int(row[k]) != row[k]:
            raise ValueError(f"Categoria não inteira: {k}")
    payload = {k:int(row[k]) for k in ('region_id','aoi_type','courier_id')}
    payload.update({k:float(row[k]) for k in ('lng','lat')})
    payload.update({k:row[k].isoformat() for k in ('accept_time','time_window_start','time_window_end')})
    if not all(math.isfinite(payload[k]) for k in ("lng", "lat")):
        raise ValueError("Coordenada não finita")
    if not (-180 <= payload["lng"] <= 180 and -90 <= payload["lat"] <= 90):
        raise ValueError("Coordenada inválida")
    if any(row[k].tzinfo is not None for k in ("accept_time", "time_window_start", "time_window_end")):
        raise ValueError("Horário com fuso não permitido")
    if row.time_window_start > row.time_window_end:
        raise ValueError("Janela invertida")
    return {'order_id':str(row.order_id),'payload':payload,'indice_silver':int(row.name)}


def source_signature():
    # A chave muda quando tamanho ou mtime dos arquivos muda; hash completo no cache miss.
    meta_path = ROOT / "models/random_forest_d/validation_metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    files = [meta_path, *(ROOT / meta["fontes"][k]["arquivo"] for k in ("silver", "particoes"))]
    return tuple((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in files)
