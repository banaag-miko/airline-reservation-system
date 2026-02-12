from functools import wraps
from flask import jsonify

def api_response(default_status=200):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)

                if isinstance(result, tuple):
                    data, status = result
                else:
                    data = result
                    status = default_status

                response = {
                    "success": 200 <= status < 300,
                    "data": data if 200 <= status < 300 else None,
                    "error": data if status >= 400 else None,
                }

                return jsonify(response), status

            except Exception as e:
                response = {
                    "success": False,
                    "data": None,
                    "error": str(e)
                }
                
                print(f"Response: {response}") 
                return jsonify(response), 500

        return wrapper
    return decorator
