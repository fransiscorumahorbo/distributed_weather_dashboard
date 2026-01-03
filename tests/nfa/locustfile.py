from __future__ import annotations

import random

from locust import HttpUser, task, between


# Mix aus Städten:
# - DE-Städte (BrightSky+OpenMeteo+WeatherAPI möglich)
# - international (mind. OpenMeteo+WeatherAPI)
CITY_POOL = [
    ("Hamburg", "Germany"),
    ("Berlin", "Germany"),
    ("Munich", "Germany"),
    ("Paris", "France"),
    ("Madrid", "Spain"),
    ("New York", "United States"),
    ("Sydney", "Australia"),
    ("Jakarta", "Indonesia"),
    ("Bangkok", "Thailand"),
]

HOT_CITY = ("Hamburg", "Germany")


class WeatherUser(HttpUser):
    # view http server
    # host wird beim Start per --host gesetzt (z.B. http://127.0.0.1:5001)

    # Realistisch “moderate load”: User warten kurz zwischen Requests
    wait_time = between(0.5, 1.5)

    def on_start(self) -> None:
        # optional: Cache “warm-up”
        city, country = HOT_CITY
        self.client.get(
            "/weather",
            params={"city": city, "country": country},
            name="/weather (warmup)",
        )

    @task(7)
    def weather_hot_city(self) -> None:
        # 70% wiederholt gleiche Stadt -> Cache-Effekt sichtbar
        self._call_weather(*HOT_CITY, name="/weather (hot)")

    @task(3)
    def weather_random_city(self) -> None:
        city, country = random.choice(CITY_POOL)
        self._call_weather(city, country, name="/weather (random)")

    def _call_weather(self, city: str, country: str, name: str) -> None:
        # locust encoded query params automatisch, aber city kann spaces haben -> ok
        with self.client.get(
            "/weather",
            params={"city": city, "country": country},
            name=name,
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"HTTP {resp.status_code}")
                return

            # Optional: simple sanity check (HTML enthält zumindest irgendwas)
            body = resp.text
            if "Weather for" not in body and "Weather unavailable" not in body:
                resp.failure("Unexpected HTML")