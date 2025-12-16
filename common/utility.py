from rest_framework.response import Response
from rest_framework import status


def get_default_query_param(request, param_name, default_value):
    """Extract query parameter with default value"""
    value = request.query_params.get(param_name, default_value)
    
    if isinstance(default_value, bool):
        return value in ['true', 'True', '1', True]
    elif isinstance(default_value, int) and value is not None:
        try:
            return int(value)
        except (ValueError, TypeError):
            return default_value
    
    return value


def get_user_from_request(request):
    """Extract authenticated user from request"""
    if hasattr(request, 'user') and request.user.is_authenticated:
        return request.user
    return None


def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    """Standardized success response"""
    response_data = {
        "success": True,
        "message": message,
    }
    if data is not None:
        response_data["data"] = data
    
    return Response(response_data, status=status_code)


def error_response(message="Error occurred", errors=None, status_code=status.HTTP_400_BAD_REQUEST):
    """Standardized error response"""
    response_data = {
        "success": False,
        "message": message,
    }
    if errors:
        response_data["errors"] = errors
    
    return Response(response_data, status=status_code)


def validate_required_fields(data, required_fields):
    """Validate required fields in request data"""
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    return True, None


def paginate_queryset(queryset, request, page_size=20):
    """Manual pagination helper"""
    try:
        limit = int(request.query_params.get('limit', page_size))
        offset = int(request.query_params.get('offset', 0))
        
        total_count = queryset.count()
        paginated_data = queryset[offset:offset + limit]
        
        return {
            'results': paginated_data,
            'count': total_count,
            'limit': limit,
            'offset': offset,
            'has_more': (offset + limit) < total_count
        }
    except (ValueError, TypeError):
        return {
            'results': queryset[:page_size],
            'count': queryset.count(),
            'limit': page_size,
            'offset': 0,
            'has_more': queryset.count() > page_size
        }