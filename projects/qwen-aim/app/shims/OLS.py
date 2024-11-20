import json
import statsmodels.api as sm

class OLS:
    def __init__(self):
        pass

    def predict(self, data):
        X = sm.add_constant(data['x'])
        model = sm.OLS(data['y'], X)
        results = model.fit()
        return {"intercept": results.params[0], "slope": results.params[1]}, len(data['x'])
