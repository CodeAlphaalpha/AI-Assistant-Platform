"""Rate limiting middleware for LinguaAI API."""

from typing import Callable
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import time

from app.core.cache import cache
from app.core.logging import get_logger

logger = get_logger("rate_limit")


class RateLimitExceeded(HTTPException):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(self, retry_after: int):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )


class RateLimiter:
    """Token bucket rate limiter using Redis."""
    
    def __init__(
        self,
        requests: int = 100,
        window: int = 60,
        prefix: str = "ratelimit",
    ):
        """
        Initialize rate limiter.
        
        Args:
            requests: Maximum number of requests allowed
            window: Time window in seconds
            prefix: Redis key prefix
        """
        self.requests = requests
        self.window = window
        self.prefix = prefix

    async def is_allowed(self, identifier: str) -> tuple[bool, int]:
        """
        Check if request is allowed.
        
        Args:
            identifier: Unique identifier (IP, user ID, API key)
        
        Returns:
            Tuple of (allowed: bool, retry_after: int)
        """
        key = f"{self.prefix}:{identifier}"
        current_time = int(time.time())
        window_start = current_time - self.window
        
        try:
            # Get current request count
            count = await cache.get(key, default=0)
            
            if isinstance(count, int):
                if count >= self.requests:
                    # Rate limit exceeded
                    ttl = await cache.get_ttl(key)
                    retry_after = max(ttl, 1)
                    return False, retry_after
                
                # Increment counter
                new_count = await cache.increment(key)
                
                # Set expiration on first request
                if new_count == 1:
                    await cache.set(key, 1, expire=self.window)
                
                return True, 0
            else:
                # Initialize counter
                await cache.set(key, 1, expire=self.window)
                return True, 0
                
        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            # Fail open - allow request if Redis is down
            return True, 0

    async def reset(self, identifier: str):
        """Reset rate limit for identifier."""
        key = f"{self.prefix}:{identifier}"
        await cache.delete(key)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to apply rate limiting to all requests."""
    
    def __init__(self, app, requests: int = 100, window: int = 60):
        super().__init__(app)
        self.limiter = RateLimiter(requests=requests, window=window)

    async def dispatch(self, request: Request, call_next: Callable):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/", "/api/v1/docs", "/api/v1/openapi.json"]:
            return await call_next(request)
        
        # Get identifier (use user ID if authenticated, otherwise IP)
        identifier = self._get_identifier(request)
        
        # Check rate limit
        allowed, retry_after = await self.limiter.is_allowed(identifier)
        
        if not allowed:
            logger.warning(f"Rate limit exceeded for {identifier}")
            raise RateLimitExceeded(retry_after)
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(self.limiter.requests)
        response.headers["X-RateLimit-Window"] = str(self.limiter.window)
        
        return response

    def _get_identifier(self, request: Request) -> str:
        """Get unique identifier for rate limiting."""
        # Try to get user from token
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            # Use token hash as identifier (more stable than IP)
            token = auth_header.replace("Bearer ", "")
            return f"token:{token[:32]}"
        
        # Fall back to IP address
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return f"ip:{forwarded.split(',')[0].strip()}"
        
        client_host = request.client.host if request.client else "unknown"
        return f"ip:{client_host}"


# Pre-configured rate limiters for different use cases
strict_limiter = RateLimiter(requests=10, window=60, prefix="strict")  # 10 req/min
standard_limiter = RateLimiter(requests=100, window=60, prefix="standard")  # 100 req/min
generous_limiter = RateLimiter(requests=1000, window=60, prefix="generous")  # 1000 req/min
upload_limiter = RateLimiter(requests=5, window=300, prefix="upload")  # 5 uploads per 5 min


async def check_rate_limit(identifier: str, limiter: RateLimiter = standard_limiter):
    """
    Dependency function to check rate limit.
    
    Example:
        @router.post("/translate")
        async def translate(
            request: TranslateRequest,
            _: None = Depends(lambda req: check_rate_limit(req.client.host))
        ):
            ...
    """
    allowed, retry_after = await limiter.is_allowed(identifier)
    if not allowed:
        raise RateLimitExceeded(retry_after)
