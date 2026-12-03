import joblib

for m in ['energy_predictor.pkl', 'range_predictor.pkl', 'anomaly_detector.pkl']:
    obj = joblib.load(f'D:/EVVERSE/models/{m}')
    print(f"{m}: {type(obj)}")
    if hasattr(obj, 'named_steps'):
        print(f"  steps: {list(obj.named_steps.keys())}")
        for k, v in obj.named_steps.items():
            print(f"    {k}: {type(v)}")
    elif hasattr(obj, 'estimators_'):
        print(f"  estimators: {len(obj.estimators_)}")
