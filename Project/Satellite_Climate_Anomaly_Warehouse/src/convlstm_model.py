"""Optional TensorFlow ConvLSTM demo for next-month 2x2 precipitation grids."""
from pathlib import Path
import numpy as np, pandas as pd

def make_sequences(grid_csv,lookback=12):
    df=pd.read_csv(grid_csv,parse_dates=["date"]); region=df.region.iloc[0]
    d=df[df.region==region]; lats=sorted(d.lat.unique()); lons=sorted(d.lon.unique())
    if len(lats)!=2 or len(lons)!=2:
        raise ValueError("Demo expects one regular 2x2 grid. Regrid real data before training.")
    frames=[]
    for date in sorted(d.date.unique()):
        part=d[d.date==date].set_index(["lat","lon"]); frame=np.zeros((2,2),np.float32)
        for i,lat in enumerate(lats):
            for j,lon in enumerate(lons): frame[i,j]=part.loc[(lat,lon),"precipitation_mm"]
        frames.append(frame)
    series=np.stack(frames); X=[]; y=[]
    for i in range(lookback,len(series)):
        X.append(series[i-lookback:i,:,:,None]); y.append(series[i,:,:,None])
    return np.asarray(X,np.float32),np.asarray(y,np.float32)

def build_and_train(grid_csv,output_path="outputs/convlstm_precipitation.keras",epochs=5):
    try:
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import ConvLSTM2D,BatchNormalization,Conv2D
    except ImportError as exc:
        raise RuntimeError("Install TensorFlow first: python -m pip install tensorflow") from exc
    X,y=make_sequences(grid_csv); split=max(1,int(.8*len(X)))
    model=Sequential([
        ConvLSTM2D(16,(2,2),padding="same",return_sequences=True,input_shape=X.shape[1:]),
        BatchNormalization(),
        ConvLSTM2D(8,(2,2),padding="same",return_sequences=False),
        BatchNormalization(),Conv2D(1,(1,1),activation="linear",padding="same")])
    model.compile(optimizer="adam",loss="mse",metrics=["mae"])
    model.fit(X[:split],y[:split],validation_data=(X[split:],y[split:]),
              epochs=epochs,batch_size=8,verbose=1)
    Path(output_path).parent.mkdir(parents=True,exist_ok=True); model.save(output_path)
    return model
