from locust import HttpUser, task, between


class ChaosUser(HttpUser):
    wait_time = between(0.5, 1.5)  # constant traffic

    @task(3)
    def memory_leak(self):
        self.client.get("/leak")

    @task(2)
    def cpu_spike(self):
        self.client.get("/cpu-burn")

    @task(2)
    def threaded_work(self):
        self.client.get("/thread-burn")
