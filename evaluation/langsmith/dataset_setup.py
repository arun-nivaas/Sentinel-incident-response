from typing import Any, Dict, List
from uuid import UUID

from langsmith import Client

from app.core.settings import settings

client = Client(
    api_key=settings.langsmith_api_key, workspace_id=settings.langsmith_workspace_id
)

DATASET_NAME = "log-analyzer-golden-v1"


def create_or_get_dataset():

    existing = list(client.list_datasets(dataset_name=DATASET_NAME))
    if existing:
        return existing[0]
    return client.create_dataset(
        dataset_name=DATASET_NAME,
        description="Golden examples for LogAnalyzerAgent field extraction evaluation",
    )


def add_examples(dataset_id: UUID):

    examples: List[Dict[str, Any]] = [
        {
            "id": "gd_001",
            "description": "Java application with complete stack trace",
            "input": {
                "raw_payload": (
                    "2026-08-06T14:32:00Z ERROR [payments-api-pod-7d9b2] "
                    "PaymentProcessingException: Failed to process checkout\n"
                    "\tat com.app.payment.PaymentService.process(PaymentService.java:142)\n"
                    "\tat com.app.payment.CheckoutController.checkout(CheckoutController.java:67)\n"
                    "endpoint=/api/v1/checkout occurrence_count=47"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "payments-api",
                "error_type": "PaymentProcessingException",
                "stack_trace": (
                    "at com.app.payment.PaymentService.process(PaymentService.java:142)\n"
                    "at com.app.payment.CheckoutController.checkout(CheckoutController.java:67)"
                ),
                "endpoint": "/api/v1/checkout",
                "occurrence_count": 47,
                "occurred_at": "2026-08-06T14:32:00Z",
            },
        },
        {
            "id": "gd_002",
            "description": "Python traceback",
            "input": {
                "raw_payload": (
                    "2026-08-06T15:12:18Z ERROR inventory-api "
                    "Traceback (most recent call last):\n"
                    'File "inventory.py", line 81, in update_stock\n'
                    'File "repository.py", line 34, in save\n'
                    "psycopg2.OperationalError: connection refused\n"
                    "endpoint=/api/v1/inventory occurrence_count=9"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "inventory-api",
                "error_type": "psycopg2.OperationalError",
                "stack_trace": (
                    'File "inventory.py", line 81, in update_stock\n'
                    'File "repository.py", line 34, in save'
                ),
                "endpoint": "/api/v1/inventory",
                "occurrence_count": 9,
                "occurred_at": "2026-08-06T15:12:18Z",
            },
        },
        {
            "id": "gd_003",
            "description": "Go panic with stack frames",
            "input": {
                "raw_payload": (
                    "2026-08-06T16:04:51Z ERROR auth-service "
                    "panic: runtime error: invalid memory address\n"
                    "main.loginHandler()\n"
                    "/app/cmd/server.go:88\n"
                    "main.main()\n"
                    "/app/cmd/server.go:45\n"
                    "endpoint=/api/v1/login occurrence_count=5"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "auth-service",
                "error_type": "panic",
                "stack_trace": ("/app/cmd/server.go:88\n/app/cmd/server.go:45"),
                "endpoint": "/api/v1/login",
                "occurrence_count": 5,
                "occurred_at": "2026-08-06T16:04:51Z",
            },
        },
        {
            "id": "gd_004",
            "description": "Java NullPointerException",
            "input": {
                "raw_payload": (
                    "2026-08-06T17:15:33Z ERROR user-profile-pod-99ab "
                    "NullPointerException: User object is null\n"
                    "\tat com.app.user.ProfileService.getProfile(ProfileService.java:65)\n"
                    "\tat com.app.user.ProfileController.fetch(ProfileController.java:20)\n"
                    "endpoint=/api/v1/profile occurrence_count=12"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "user-profile",
                "error_type": "NullPointerException",
                "stack_trace": (
                    "at com.app.user.ProfileService.getProfile(ProfileService.java:65)\n"
                    "at com.app.user.ProfileController.fetch(ProfileController.java:20)"
                ),
                "endpoint": "/api/v1/profile",
                "occurrence_count": 12,
                "occurred_at": "2026-08-06T17:15:33Z",
            },
        },
        {
            "id": "gd_005",
            "description": "No stack trace available",
            "input": {
                "raw_payload": (
                    "2026-08-06T18:01:44Z ERROR email-service "
                    "SMTPConnectionException: SMTP server unavailable\n"
                    "endpoint=/api/v1/send-email occurrence_count=21"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "email-service",
                "error_type": "SMTPConnectionException",
                "stack_trace": None,
                "endpoint": "/api/v1/send-email",
                "occurrence_count": 21,
                "occurred_at": "2026-08-06T18:01:44Z",
            },
        },
        {
            "id": "gd_006",
            "description": "Missing endpoint",
            "input": {
                "raw_payload": (
                    "2026-08-06T19:20:10Z ERROR notification-pod-a23 "
                    "NotificationException: Queue timeout\n"
                    "\tat com.app.notify.QueueService.publish(QueueService.java:33)\n"
                    "occurrence_count=4"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "notification",
                "error_type": "NotificationException",
                "stack_trace": (
                    "at com.app.notify.QueueService.publish(QueueService.java:33)"
                ),
                "endpoint": None,
                "occurrence_count": 4,
                "occurred_at": "2026-08-06T19:20:10Z",
            },
        },
        {
            "id": "gd_007",
            "description": "Missing occurrence count",
            "input": {
                "raw_payload": (
                    "2026-08-06T20:41:55Z ERROR order-service "
                    "OrderValidationException: Invalid order state\n"
                    "\tat com.app.order.OrderValidator.validate(OrderValidator.java:41)\n"
                    "endpoint=/api/v1/orders"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "order-service",
                "error_type": "OrderValidationException",
                "stack_trace": (
                    "at com.app.order.OrderValidator.validate(OrderValidator.java:41)"
                ),
                "endpoint": "/api/v1/orders",
                "occurrence_count": None,
                "occurred_at": "2026-08-06T20:41:55Z",
            },
        },
        {
            "id": "gd_008",
            "description": "All fields present with Kubernetes pod suffix",
            "input": {
                "raw_payload": (
                    "2026-08-06T21:15:08Z ERROR [recommendation-svc-pod-11ac9] "
                    "ModelLoadException: Failed to load ranking model v3.2\n"
                    "\tat com.app.ml.ModelLoader.load(ModelLoader.java:78)\n"
                    "\tat com.app.recommendation.RecommendationService.init(RecommendationService.java:22)\n"
                    "endpoint=/api/v1/recommendations occurrence_count=1"
                ),
                "source": "webhook",
            },
            "expected": {
                "service_name": "recommendation-svc",
                "error_type": "ModelLoadException",
                "stack_trace": (
                    "at com.app.ml.ModelLoader.load(ModelLoader.java:78)\n"
                    "at com.app.recommendation.RecommendationService.init(RecommendationService.java:22)"
                ),
                "endpoint": "/api/v1/recommendations",
                "occurrence_count": 1,
                "occurred_at": "2026-08-06T21:15:08Z",
            },
        },
    ]

    for ex in examples:
        client.create_example(
            inputs=ex["input"],
            outputs=ex["expected"],
            dataset_id=dataset_id,
        )


if __name__ == "__main__":
    dataset = create_or_get_dataset()
    add_examples(dataset.id)
    print(f"Dataset ready: {dataset.name} ({dataset.id})")
