import json
import os
import shims

from shims.OLS import OLS
from pyhypercycle_aim import JSONResponseCORS, SimpleQueue, aim_uri

PORT = int(os.environ.get("PORT", "4000"))

class RegressionAim(SimpleQueue):
    manifest = {}

    def __init__(self):
        self.model = OLS()
        self.manifest = json.loads("{\"name\": \"OLS\", \"short_name\": \"ols\", \"version\": \"0.1\", \"documentation_url\": \"https://www.statsmodels.org/stable/examples/notebooks/generated/ols.html\", \"license\": \"unspecified\", \"terms_of_service\": \"\"}")

    
    @aim_uri(
        uri="/predict",
        methods=["POST"],
        endpoint_manifest={
            "input_headers": {},
            "documentation": "Perform OLS regression on lists of x and y values and return the slope and intercept."
        },
    )
    async def Predict(self, request):
        body = await request.json()
        
        data = body["data"]
        
        costs = [
            {"currency": "ProcessingUnits", "min": 0, "max": 0, "estimated_cost": 0}
        ]
        if request.headers.get("cost_only"):
            return JSONResponseCORS({"costs": costs})
        costs[0]["used"] = 0
        result = self.model.predict(data)
        if isinstance(result, tuple) and len(result) == 2:
            response, cost = result
        else:
            response, cost = result, 0
        
        costs[0]["estimated_cost"] = max(costs[0]["estimated_cost"], cost)
        costs[0]["used"] = cost
        return JSONResponseCORS(
            {"result": response}, costs=costs
        )
    

def main():
    app = RegressionAim()
    app.run(uvicorn_kwargs={"port": PORT, "host": "0.0.0.0"})

if __name__ == "__main__":
    main()