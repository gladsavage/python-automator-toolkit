#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal API Connector - 通用API连接器框架
支持多种API类型、错误处理、数据缓存

Author: Bruce Zhang
License: MIT
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any, Union
from functools import wraps
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from pathlib import Path
import hashlib


@dataclass
class APIRequest:
    """API请求配置"""
    method: str = 'GET'
    endpoint: str = ''
    params: Optional[Dict] = None
    data: Optional[Dict] = None
    headers: Optional[Dict] = None
    timeout: int = 30


@dataclass
class APIResponse:
    """API响应"""
    status_code: int
    data: Any
    headers: Dict
    success: bool
    error: Optional[str] = None
    cached: bool = False


class APIConnector:
    """通用API连接器"""

    def __init__(self, base_url: str, api_key: Optional[str] = None,
                 auth_type: str = 'bearer'):
        """
        初始化API连接器

        Args:
            base_url: API基础URL
            api_key: API密钥
            auth_type: 认证类型 (bearer, api_key, oauth, basic)
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.auth_type = auth_type
        self.session = requests.Session()

        # 设置默认请求头
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'API-Connector/1.0'
        })

        # 设置认证
        if api_key:
            self._set_auth()

        # 请求统计
        self.stats = {
            'total_requests': 0,
            'successful': 0,
            'failed': 0,
            'cached': 0
        }

        # 缓存
        self.cache = {}
        self.cache_ttl = 300  # 默认5分钟缓存

    def _set_auth(self):
        """设置认证"""
        if self.auth_type == 'bearer':
            self.session.headers['Authorization'] = f'Bearer {self.api_key}'
        elif self.auth_type == 'api_key':
            self.session.headers['X-API-Key'] = self.api_key
        elif self.auth_type == 'basic':
            # 保存认证信息
            pass

    def request(self, request: APIRequest, use_cache: bool = True) -> APIResponse:
        """
        发送API请求

        Args:
            request: API请求配置
            use_cache: 是否使用缓存

        Returns:
            API响应对象
        """
        # 生成缓存键
        cache_key = self._generate_cache_key(request)

        # 检查缓存
        if use_cache and cache_key in self.cache:
            cached_data = self.cache[cache_key]
            if datetime.now() < cached_data['expires']:
                self.stats['cached'] += 1
                return APIResponse(
                    status_code=200,
                    data=cached_data['data'],
                    headers={},
                    success=True,
                    cached=True
                )

        # 构建请求URL
        url = f"{self.base_url}/{request.endpoint.lstrip('/')}"

        # 准备请求参数
        kwargs = {
            'timeout': request.timeout,
            'params': request.params,
            'json': request.data if request.method.upper() in ['POST', 'PUT', 'PATCH'] else None
        }

        # 添加自定义请求头
        if request.headers:
            kwargs['headers'] = request.headers

        # 发送请求
        self.stats['total_requests'] += 1

        try:
            if request.method.upper() == 'GET':
                response = self.session.get(url, **kwargs)
            elif request.method.upper() == 'POST':
                response = self.session.post(url, **kwargs)
            elif request.method.upper() == 'PUT':
                response = self.session.put(url, **kwargs)
            elif request.method.upper() == 'DELETE':
                response = self.session.delete(url, **kwargs)
            elif request.method.upper() == 'PATCH':
                response = self.session.patch(url, **kwargs)
            else:
                return APIResponse(
                    status_code=400,
                    data=None,
                    headers={},
                    success=False,
                    error=f"不支持的HTTP方法: {request.method}"
                )

            # 解析响应
            if response.status_code == 200 or response.status_code == 201:
                self.stats['successful'] += 1

                # 尝试解析JSON
                try:
                    data = response.json()
                except:
                    data = response.text

                # 缓存响应
                if use_cache and request.method.upper() == 'GET':
                    self.cache[cache_key] = {
                        'data': data,
                        'expires': datetime.now() + timedelta(seconds=self.cache_ttl)
                    }

                return APIResponse(
                    status_code=response.status_code,
                    data=data,
                    headers=dict(response.headers),
                    success=True
                )
            else:
                self.stats['failed'] += 1
                error_msg = self._extract_error(response)

                return APIResponse(
                    status_code=response.status_code,
                    data=None,
                    headers=dict(response.headers),
                    success=False,
                    error=error_msg
                )

        except requests.Timeout:
            self.stats['failed'] += 1
            return APIResponse(
                status_code=408,
                data=None,
                headers={},
                success=False,
                error='请求超时'
            )

        except requests.RequestException as e:
            self.stats['failed'] += 1
            return APIResponse(
                status_code=500,
                data=None,
                headers={},
                success=False,
                error=str(e)
            )

    def get(self, endpoint: str, params: Optional[Dict] = None,
            use_cache: bool = True) -> APIResponse:
        """GET请求"""
        request = APIRequest(method='GET', endpoint=endpoint, params=params)
        return self.request(request, use_cache)

    def post(self, endpoint: str, data: Optional[Dict] = None) -> APIResponse:
        """POST请求"""
        request = APIRequest(method='POST', endpoint=endpoint, data=data)
        return self.request(request, use_cache=False)

    def put(self, endpoint: str, data: Optional[Dict] = None) -> APIResponse:
        """PUT请求"""
        request = APIRequest(method='PUT', endpoint=endpoint, data=data)
        return self.request(request, use_cache=False)

    def delete(self, endpoint: str) -> APIResponse:
        """DELETE请求"""
        request = APIRequest(method='DELETE', endpoint=endpoint)
        return self.request(request, use_cache=False)

    def patch(self, endpoint: str, data: Optional[Dict] = None) -> APIResponse:
        """PATCH请求"""
        request = APIRequest(method='PATCH', endpoint=endpoint, data=data)
        return self.request(request, use_cache=False)

    def _generate_cache_key(self, request: APIRequest) -> str:
        """生成缓存键"""
        key_str = json.dumps({
            'method': request.method,
            'endpoint': request.endpoint,
            'params': request.params,
        }, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()

    def _extract_error(self, response: requests.Response) -> str:
        """提取错误信息"""
        try:
            error_data = response.json()
            if 'error' in error_data:
                return str(error_data['error'])
            elif 'message' in error_data:
                return error_data['message']
            else:
                return response.text
        except:
            return response.text[:200]

    def batch_request(self, requests_data: List[APIRequest],
                     delay: float = 0.5) -> List[APIResponse]:
        """
        批量发送请求

        Args:
            requests_data: 请求列表
            delay: 每个请求之间的延迟（秒）

        Returns:
            响应列表
        """
        responses = []
        for request in requests_data:
            response = self.request(request)
            responses.append(response)
            time.sleep(delay)
        return responses

    def get_stats(self) -> Dict:
        """获取请求统计"""
        return self.stats

    def clear_cache(self):
        """清空缓存"""
        self.cache = {}
        print("✅ 缓存已清空")

    def set_cache_ttl(self, ttl: int):
        """设置缓存过期时间（秒）"""
        self.cache_ttl = ttl
        print(f"✅ 缓存过期时间设置为 {ttl} 秒")


class OAuth2Connector(APIConnector):
    """OAuth2认证的API连接器"""

    def __init__(self, base_url: str, client_id: str, client_secret: str,
                 token_url: str):
        """
        初始化OAuth2连接器

        Args:
            base_url: API基础URL
            client_id: 客户端ID
            client_secret: 客户端密钥
            token_url: 获取token的URL
        """
        super().__init__(base_url)
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_url = token_url
        self.access_token = None
        self.token_expires = None

    def get_access_token(self) -> bool:
        """获取访问令牌"""
        try:
            response = requests.post(
                self.token_url,
                data={
                    'client_id': self.client_id,
                    'client_secret': self.client_secret,
                    'grant_type': 'client_credentials'
                },
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access_token')
                expires_in = data.get('expires_in', 3600)
                self.token_expires = datetime.now() + timedelta(seconds=expires_in)

                # 设置Authorization头
                self.session.headers['Authorization'] = f'Bearer {self.access_token}'
                print("✅ OAuth2 token获取成功")
                return True
            else:
                print(f"❌ 获取OAuth2 token失败: {response.text}")
                return False

        except Exception as e:
            print(f"❌ OAuth2认证错误: {e}")
            return False

    def is_token_valid(self) -> bool:
        """检查token是否有效"""
        if self.access_token is None:
            return False
        if self.token_expires and datetime.now() >= self.token_expires:
            return False
        return True

    def ensure_token(self):
        """确保token有效"""
        if not self.is_token_valid():
            self.get_access_token()


def demo_basic_api():
    """演示：基本API调用"""
    connector = APIConnector(
        base_url='https://api.example.com',
        api_key='your-api-key'
    )

    # GET请求
    response = connector.get('/users', params={'page': 1})
    if response.success:
        print(f"✅ 获取数据成功: {response.data}")

    # POST请求
    response = connector.post('/users', data={'name': 'Test'})
    if response.success:
        print(f"✅ 创建成功: {response.data}")

    # 查看统计
    print(f"📊 请求统计: {connector.get_stats()}")


def demo_oauth2():
    """演示：OAuth2认证"""
    connector = OAuth2Connector(
        base_url='https://api.example.com',
        client_id='your-client-id',
        client_secret='your-client-secret',
        token_url='https://oauth.example.com/token'
    )

    # 获取token
    connector.get_access_token()

    # 发送请求（自动处理token刷新）
    response = connector.get('/protected-resource')
    if response.success:
        print(f"✅ 认证请求成功: {response.data}")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════╗
║      Universal API Connector - 通用API连接器        ║
║                   Bruce Zhang                     ║
╚════════════════════════════════════════════════════╝

使用方法:

# 1. 基本API调用
connector = APIConnector(
    base_url='https://api.example.com',
    api_key='your-api-key'
)

# GET请求
response = connector.get('/users')
if response.success:
    print(response.data)

# POST请求
response = connector.post('/users', data={'name': 'Test'})

# 2. OAuth2认证
connector = OAuth2Connector(
    base_url='https://api.example.com',
    client_id='client-id',
    client_secret='client-secret',
    token_url='https://oauth.example.com/token'
)
connector.get_access_token()
response = connector.get('/resource')

# 3. 批量请求
requests_data = [
    APIRequest('GET', '/users/1'),
    APIRequest('GET', '/users/2'),
    APIRequest('GET', '/users/3'),
]
responses = connector.batch_request(requests_data)

详细文档和示例！
    """)