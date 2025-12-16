from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .controller import TransactionController


class TransactionAPIView(APIView):
    """API view for transaction operations"""
    
    permission_classes = [IsAuthenticated]
    transaction_controller = TransactionController()
    
    @classmethod
    def post(cls, request):
        return cls.transaction_controller.create_transaction(request)
    
    @classmethod
    def get(cls, request):
        return cls.transaction_controller.get_transactions(request)


class TransactionDetailAPIView(APIView):
    """API view for individual transaction operations"""
    
    permission_classes = [IsAuthenticated]
    transaction_controller = TransactionController()
    
    @classmethod
    def delete(cls, request, transaction_id):
        return cls.transaction_controller.delete_transaction(request, transaction_id)


class TransactionSummaryAPIView(APIView):
    """API view for transaction analytics summary"""
    
    permission_classes = [IsAuthenticated]
    transaction_controller = TransactionController()
    
    @classmethod
    def get(cls, request):
        return cls.transaction_controller.get_transaction_summary(request)