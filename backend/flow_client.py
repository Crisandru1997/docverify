import hashlib
import hmac

import requests


class FlowClient:
    def __init__(self, api_key: str, secret_key: str, sandbox: bool = True):
        self.api_key    = api_key
        self.secret_key = secret_key
        self.base_url   = "https://sandbox.flow.cl/api" if sandbox else "https://www.flow.cl/api"

    def _sign(self, params: dict) -> str:
        msg = "".join(f"{k}{v}" for k, v in sorted(params.items()))
        return hmac.new(self.secret_key.encode(), msg.encode(), hashlib.sha256).hexdigest()

    def _post(self, endpoint: str, params: dict) -> dict:
        params["apiKey"] = self.api_key
        params["s"]      = self._sign(params)
        r = requests.post(f"{self.base_url}/{endpoint}", data=params, timeout=15)
        if not r.ok:
            raise ValueError(f"Flow {endpoint} {r.status_code}: {r.text}")
        return r.json()

    def _get(self, endpoint: str, params: dict) -> dict:
        params["apiKey"] = self.api_key
        params["s"]      = self._sign(params)
        r = requests.get(f"{self.base_url}/{endpoint}", params=params, timeout=15)
        if not r.ok:
            raise ValueError(f"Flow {endpoint} {r.status_code}: {r.text}")
        return r.json()

    def create_customer(self, name: str, email: str, external_id: str) -> dict:
        return self._post("customer/create", {
            "name": name, "email": email, "externalId": external_id,
        })

    def register_card(self, customer_id: str, url_return: str) -> dict:
        return self._post("customer/register", {
            "customerId": customer_id, "url_return": url_return,
        })

    def get_register_status(self, token: str) -> dict:
        return self._get("customer/getRegisterStatus", {"token": token})

    def create_subscription(self, plan_id: str, customer_id: str) -> dict:
        return self._post("subscription/create", {
            "planId": plan_id, "customerId": customer_id,
        })

    def cancel_subscription(self, subscription_id: str) -> dict:
        return self._post("subscription/cancel", {"subscriptionId": subscription_id})

    def get_subscription(self, subscription_id: str) -> dict:
        return self._get("subscription/get", {"subscriptionId": subscription_id})

    def create_payment(self, commerce_order: str, subject: str, amount: int,
                       email: str, url_confirmation: str, url_return: str) -> dict:
        return self._post("payment/create", {
            "commerceOrder":   commerce_order,
            "subject":         subject,
            "amount":          str(amount),
            "email":           email,
            "urlConfirmation": url_confirmation,
            "urlReturn":       url_return,
        })

    def get_payment_status(self, token: str) -> dict:
        return self._get("payment/getStatus", {"token": token})
