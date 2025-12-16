from django.db.models import Sum, Q, Count
from rest_framework import status
from datetime import datetime
from decimal import Decimal
from .models import Transaction
from .serializers import (
    TransactionSerializer,
    TransactionCreateSerializer,
    TransactionSummarySerializer
)
from common.utility import (
    success_response,
    error_response,
    get_default_query_param,
    paginate_queryset
)
from transection_system import settings
logger = settings.logger


class TransactionController:
    """Controller for transaction-related operations"""
    
    @classmethod
    def create_transaction(cls, request):
        """Create a new transaction"""
        try:
            user = request.user
            
            if not user.is_authenticated:
                return error_response(
                    message="Authentication required",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            serializer = TransactionCreateSerializer(data=request.data)
            
            if serializer.is_valid():
                transaction = serializer.save(user=user)
                logger.info(f"Transaction created: {transaction.id} by user {user.email}")
                
                transaction_data = TransactionSerializer(transaction).data
                return success_response(
                    data=transaction_data,
                    message="Transaction created successfully",
                    status_code=status.HTTP_201_CREATED
                )
            
            logger.warning(f"Transaction creation failed: {serializer.errors}")
            return error_response(
                message="Transaction creation failed",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )
            
        except Exception as e:
            logger.error(f"Error creating transaction: {str(e)}")
            return error_response(
                message="An error occurred while creating transaction",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @classmethod
    def get_transactions(cls, request):
        """Get user transactions with filters"""
        try:
            user = request.user
            
            if not user.is_authenticated:
                return error_response(
                    message="Authentication required",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            queryset = Transaction.objects.filter(user=user)
            
            # Apply filters
            transaction_type = get_default_query_param(request, "type", None)
            if transaction_type in ['credit', 'debit']:
                queryset = queryset.filter(type=transaction_type)
            
            # Date range filter
            start_date = get_default_query_param(request, "start_date", None)
            end_date = get_default_query_param(request, "end_date", None)
            
            if start_date:
                try:
                    start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
                    queryset = queryset.filter(timestamp__gte=start_date_obj)
                except ValueError:
                    pass
            
            if end_date:
                try:
                    end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
                    queryset = queryset.filter(timestamp__lte=end_date_obj)
                except ValueError:
                    pass
            
            # Amount range filter
            min_amount = get_default_query_param(request, "min_amount", None)
            if min_amount:
                try:
                    queryset = queryset.filter(amount__gte=Decimal(min_amount))
                except (ValueError, TypeError):
                    pass
            
            max_amount = get_default_query_param(request, "max_amount", None)
            if max_amount:
                try:
                    queryset = queryset.filter(amount__lte=Decimal(max_amount))
                except (ValueError, TypeError):
                    pass
            
            # Ordering
            order_by = get_default_query_param(request, "order_by", "timestamp")
            order = get_default_query_param(request, "order", "desc")
            
            if order == "asc":
                queryset = queryset.order_by(order_by)
            else:
                queryset = queryset.order_by(f"-{order_by}")
            
            # Pagination
            paginated = paginate_queryset(queryset, request, page_size=20)
            
            serializer = TransactionSerializer(paginated['results'], many=True)
            
            response_data = {
                'transactions': serializer.data,
                'pagination': {
                    'count': paginated['count'],
                    'limit': paginated['limit'],
                    'offset': paginated['offset'],
                    'has_more': paginated['has_more']
                }
            }
            
            logger.info(f"Retrieved {len(serializer.data)} transactions for user {user.email}")
            
            return success_response(
                data=response_data,
                message="Transactions retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error retrieving transactions: {str(e)}")
            return error_response(
                message="An error occurred while retrieving transactions",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @classmethod
    def get_transaction_summary(cls, request):
        """Get transaction summary analytics"""
        try:
            user = request.user
            
            if not user.is_authenticated:
                return error_response(
                    message="Authentication required",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            transactions = Transaction.objects.filter(user=user)
            
            # Calculate totals
            credits = transactions.filter(type='credit').aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')
            
            debits = transactions.filter(type='debit').aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')
            
            balance = credits - debits
            
            transaction_count = transactions.count()
            
            summary_data = {
                'total_credits': credits,
                'total_debits': debits,
                'current_balance': balance,
                'transaction_count': transaction_count
            }
            
            serializer = TransactionSummarySerializer(summary_data)
            
            logger.info(f"Transaction summary generated for user {user.email}")
            
            return success_response(
                data=serializer.data,
                message="Transaction summary retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error generating transaction summary: {str(e)}")
            return error_response(
                message="An error occurred while generating summary",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @classmethod
    def delete_transaction(cls, request, transaction_id):
        """Delete a transaction"""
        try:
            user = request.user
            
            if not user.is_authenticated:
                return error_response(
                    message="Authentication required",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            try:
                transaction = Transaction.objects.get(id=transaction_id, user=user)
            except Transaction.DoesNotExist:
                return error_response(
                    message="Transaction not found",
                    status_code=status.HTTP_404_NOT_FOUND
                )
            
            transaction.delete()
            logger.info(f"Transaction {transaction_id} deleted by user {user.email}")
            
            return success_response(
                message="Transaction deleted successfully",
                status_code=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Error deleting transaction: {str(e)}")
            return error_response(
                message="An error occurred while deleting transaction",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )