
import pandas as pd
from sklearn.linear_model import LinearRegression

class DemandForecaster:
    def __init__(self):
        self.model = LinearRegression()
        self.fitted = False
        self.last_row = None

    def fit(self, features: pd.DataFrame):
        X = features[["dow","week","month","lag_1","lag_7","lag_14","roll7"]]
        y = features["pages"]
        self.model.fit(X, y)
        self.fitted = True
        self.last_row = features.iloc[-1]

    def forecast(self, horizon:int=14):
        if not self.fitted:
            raise RuntimeError("Model not fitted")
        forecasts = []
        # naive forward simulation using last known lags/roll
        last = self.last_row.copy()
        for i in range(1, horizon+1):
            # advance date parts simply by incrementing weekday; week/month reuse last (approximation)
            dow = (int(last["dow"]) + 1) % 7
            week = int(last["week"])
            month = int(last["month"])
            X_row = [[dow, week, month, last["pages"], last["lag_7"], last["lag_14"], last["roll7"]]]
            yhat = float(self.model.predict(X_row)[0])
            yhat = max(0, yhat)
            forecasts.append(yhat)
            # update lags for next step
            last["lag_14"] = last["lag_7"]
            last["lag_7"] = last["pages"]
            last["pages"] = yhat
            last["roll7"] = (last["roll7"]*6 + yhat)/7.0
            last["dow"] = dow
        return forecasts
