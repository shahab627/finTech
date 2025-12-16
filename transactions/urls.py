from django.urls import path
from .views import TransactionAPIView, TransactionDetailAPIView, TransactionSummaryAPIView

urlpatterns = [
    path('', TransactionAPIView.as_view(), name='transactions'),
    path('summary', TransactionSummaryAPIView.as_view(), name='transaction-summary'),
    path('<int:transaction_id>', TransactionDetailAPIView.as_view(), name='transaction-detail'),
]