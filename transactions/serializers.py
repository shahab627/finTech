from rest_framework import serializers
from .models import Transaction
from decimal import Decimal


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model"""
    
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Transaction
        fields = ['id', 'amount', 'type', 'description', 'timestamp', 'user_email']
        read_only_fields = ['id', 'timestamp', 'user_email']
    
    def validate_amount(self, value):
        """Validate amount is positive"""
        if value <= Decimal('0'):
            raise serializers.ValidationError("Amount must be positive")
        return value
    
    def validate_type(self, value):
        """Validate transaction type"""
        if value not in ['credit', 'debit']:
            raise serializers.ValidationError("Type must be 'credit' or 'debit'")
        return value


class TransactionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating transactions"""
    
    class Meta:
        model = Transaction
        fields = ['amount', 'type', 'description']
    
    def validate_amount(self, value):
        if value <= Decimal('0'):
            raise serializers.ValidationError("Amount must be positive")
        return value


class TransactionSummarySerializer(serializers.Serializer):
    """Serializer for transaction summary"""
    
    total_credits = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_debits = serializers.DecimalField(max_digits=15, decimal_places=2)
    current_balance = serializers.DecimalField(max_digits=15, decimal_places=2)
    transaction_count = serializers.IntegerField()