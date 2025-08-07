"""
HTTP Client Wrapper for AI Services
Provides a proper wrapper around httpx.AsyncClient for use with AI libraries
"""

import httpx
from typing import Optional, Dict, Any


class AsyncHttpxClientWrapper(httpx.AsyncClient):
    """
    A wrapper around httpx.AsyncClient that properly subclasses it
    to avoid _state attribute errors and removes proxies support
    """
    
    def __init__(
        self,
        *,
        timeout: Optional[httpx.Timeout] = None,
        limits: Optional[httpx.Limits] = None,
        http2: bool = False,
        **kwargs
    ):
        # Remove proxies if present (not supported in newer httpx versions)
        if 'proxies' in kwargs:
            del kwargs['proxies']
        
        # Initialize the parent httpx.AsyncClient
        super().__init__(
            timeout=timeout,
            limits=limits,
            http2=http2,
            **kwargs
        )


# Alternative wrapper if you need to wrap instead of subclass
class AsyncHttpxClientWrapperAlt:
    """
    Alternative wrapper that delegates all attributes to the underlying client
    Use this only if you cannot subclass httpx.AsyncClient
    """
    
    def __init__(
        self,
        *,
        timeout: Optional[httpx.Timeout] = None,
        limits: Optional[httpx.Limits] = None,
        http2: bool = False,
        **kwargs
    ):
        # Remove proxies if present
        if 'proxies' in kwargs:
            del kwargs['proxies']
        
        self._client = httpx.AsyncClient(
            timeout=timeout,
            limits=limits,
            http2=http2,
            **kwargs
        )
    
    async def aclose(self):
        """Delegate aclose to the underlying client"""
        await self._client.aclose()
    
    def __getattr__(self, name):
        """Delegate all other attributes to the underlying client"""
        return getattr(self._client, name)
    
    def __enter__(self):
        """Support context manager"""
        return self._client.__enter__()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Support context manager"""
        return self._client.__exit__(exc_type, exc_val, exc_tb)
    
    async def __aenter__(self):
        """Support async context manager"""
        return await self._client.__aenter__()
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Support async context manager"""
        return await self._client.__aexit__(exc_type, exc_val, exc_tb) 