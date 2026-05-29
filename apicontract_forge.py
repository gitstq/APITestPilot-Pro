#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APIContract-Forge 🔧
轻量级API契约测试与文档同步引擎
Lightweight API Contract Testing & Documentation Sync Engine

Author: APIContract-Forge Team
License: MIT
Version: 1.0.0
"""

import argparse
import json
import sys
import os
import re
import time
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
import urllib.request
import urllib.error
import ssl


class LogLevel(Enum):
    """日志级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class TestStatus(Enum):
    """测试状态"""
    PASSED = "✅ PASSED"
    FAILED = "❌ FAILED"
    SKIPPED = "⏭️ SKIPPED"
    ERROR = "💥 ERROR"


class ContractFormat(Enum):
    """契约格式类型"""
    OPENAPI = "openapi"
    POSTMAN = "postman"
    HAR = "har"
    CURL = "curl"
    CUSTOM = "custom"


@dataclass
class APIEndpoint:
    """API端点定义"""
    method: str
    path: str
    summary: str = ""
    description: str = ""
    parameters: List[Dict] = field(default_factory=list)
    request_body: Optional[Dict] = None
    responses: Dict[int, Dict] = field(default_factory=dict)
    headers: Dict[str, str] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)


@dataclass
class ContractTest:
    """契约测试定义"""
    name: str
    endpoint: APIEndpoint
    expected_status: int
    expected_schema: Optional[Dict] = None
    test_data: Optional[Dict] = None
    headers: Dict[str, str] = field(default_factory=dict)
    timeout: int = 30


@dataclass
class TestResult:
    """测试结果"""
    test_name: str
    status: TestStatus
    duration_ms: float
    message: str = ""
    actual_response: Optional[Dict] = None
    expected_response: Optional[Dict] = None
    diff_details: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ContractReport:
    """契约测试报告"""
    title: str
    start_time: str
    end_time: str
    total_tests: int
    passed: int
    failed: int
    skipped: int
    errors: int
    results: List[TestResult]
    summary: Dict[str, Any] = field(default_factory=dict)


class Logger:
    """日志记录器"""
    
    def __init__(self, level: LogLevel = LogLevel.INFO, use_colors: bool = True):
        self.level = level
        self.use_colors = use_colors
        self.colors = {
            "DEBUG": "\033[36m",      # Cyan
            "INFO": "\033[32m",       # Green
            "WARNING": "\033[33m",    # Yellow
            "ERROR": "\033[31m",      # Red
            "RESET": "\033[0m",       # Reset
            "BOLD": "\033[1m",        # Bold
        }
    
    def _log(self, level: LogLevel, message: str):
        if self._should_log(level):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if self.use_colors:
                color = self.colors.get(level.value, "")
                reset = self.colors["RESET"]
                bold = self.colors["BOLD"]
                print(f"{color}[{timestamp}] {bold}[{level.value}]{reset} {message}")
            else:
                print(f"[{timestamp}] [{level.value}] {message}")
    
    def _should_log(self, level: LogLevel) -> bool:
        levels = [LogLevel.DEBUG, LogLevel.INFO, LogLevel.WARNING, LogLevel.ERROR]
        return levels.index(level) >= levels.index(self.level)
    
    def debug(self, message: str):
        self._log(LogLevel.DEBUG, message)
    
    def info(self, message: str):
        self._log(LogLevel.INFO, message)
    
    def warning(self, message: str):
        self._log(LogLevel.WARNING, message)
    
    def error(self, message: str):
        self._log(LogLevel.ERROR, message)


class SchemaValidator:
    """JSON Schema验证器"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
    
    def validate(self, data: Any, schema: Dict) -> Tuple[bool, List[str]]:
        """验证数据是否符合schema"""
        errors = []
        
        if not isinstance(schema, dict):
            return True, []
        
        # 类型检查
        if "type" in schema:
            valid, error = self._check_type(data, schema["type"])
            if not valid:
                errors.append(error)
                return False, errors
        
        # 对象属性检查
        if schema.get("type") == "object" and "properties" in schema:
            if not isinstance(data, dict):
                errors.append(f"Expected object, got {type(data).__name__}")
            else:
                for prop, prop_schema in schema["properties"].items():
                    if prop in data:
                        valid, prop_errors = self.validate(data[prop], prop_schema)
                        if not valid:
                            errors.extend([f"[{prop}] {e}" for e in prop_errors])
                    elif prop_schema.get("required", False):
                        errors.append(f"Missing required property: {prop}")
        
        # 数组检查
        if schema.get("type") == "array" and "items" in schema:
            if not isinstance(data, list):
                errors.append(f"Expected array, got {type(data).__name__}")
            else:
                for i, item in enumerate(data):
                    valid, item_errors = self.validate(item, schema["items"])
                    if not valid:
                        errors.extend([f"[{i}] {e}" for e in item_errors])
        
        # 枚举检查
        if "enum" in schema and data not in schema["enum"]:
            errors.append(f"Value {data} not in enum {schema['enum']}")
        
        # 字符串格式检查
        if schema.get("type") == "string":
            if "minLength" in schema and len(data) < schema["minLength"]:
                errors.append(f"String length {len(data)} < minLength {schema['minLength']}")
            if "maxLength" in schema and len(data) > schema["maxLength"]:
                errors.append(f"String length {len(data)} > maxLength {schema['maxLength']}")
            if "pattern" in schema and not re.match(schema["pattern"], data):
                errors.append(f"String does not match pattern: {schema['pattern']}")
        
        # 数值范围检查
        if schema.get("type") in ["number", "integer"]:
            if "minimum" in schema and data < schema["minimum"]:
                errors.append(f"Value {data} < minimum {schema['minimum']}")
            if "maximum" in schema and data > schema["maximum"]:
                errors.append(f"Value {data} > maximum {schema['maximum']}")
        
        return len(errors) == 0, errors
    
    def _check_type(self, data: Any, expected_type: str) -> Tuple[bool, str]:
        """检查数据类型"""
        type_map = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None),
        }
        
        if expected_type == "integer":
            if not isinstance(data, int) or isinstance(data, bool):
                return False, f"Expected integer, got {type(data).__name__}"
        elif expected_type == "number":
            if not isinstance(data, (int, float)) or isinstance(data, bool):
                return False, f"Expected number, got {type(data).__name__}"
        else:
            expected = type_map.get(expected_type)
            if expected and not isinstance(data, expected):
                return False, f"Expected {expected_type}, got {type(data).__name__}"
        
        return True, ""


class HTTPClient:
    """HTTP客户端"""
    
    def __init__(self, logger: Logger, timeout: int = 30):
        self.logger = logger
        self.timeout = timeout
        self.ssl_context = ssl.create_default_context()
        self.ssl_context.check_hostname = False
        self.ssl_context.verify_mode = ssl.CERT_NONE
    
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[Union[str, bytes]] = None,
        json_data: Optional[Dict] = None
    ) -> Tuple[int, Dict[str, str], Any]:
        """发送HTTP请求"""
        
        if json_data is not None:
            data = json.dumps(json_data).encode('utf-8')
            headers = headers or {}
            headers['Content-Type'] = 'application/json'
        
        req = urllib.request.Request(
            url,
            data=data.encode('utf-8') if isinstance(data, str) else data,
            headers=headers or {},
            method=method.upper()
        )
        
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ssl_context) as response:
                status = response.getcode()
                response_headers = dict(response.headers)
                
                try:
                    body = json.loads(response.read().decode('utf-8'))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    body = response.read().decode('utf-8', errors='replace')
                
                return status, response_headers, body
        
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', errors='replace')
            try:
                body = json.loads(body)
            except json.JSONDecodeError:
                pass
            return e.code, dict(e.headers), body
        
        except urllib.error.URLError as e:
            raise ConnectionError(f"Request failed: {e.reason}")
        
        except Exception as e:
            raise RuntimeError(f"Unexpected error: {str(e)}")


class ContractParser:
    """契约文件解析器"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
    
    def parse(self, file_path: str) -> List[APIEndpoint]:
        """解析契约文件"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Contract file not found: {file_path}")
        
        content = path.read_text(encoding='utf-8')
        
        # 检测格式
        format_type = self._detect_format(content, path.suffix)
        self.logger.info(f"Detected contract format: {format_type.value}")
        
        if format_type == ContractFormat.OPENAPI:
            return self._parse_openapi(content)
        elif format_type == ContractFormat.POSTMAN:
            return self._parse_postman(content)
        elif format_type == ContractFormat.HAR:
            return self._parse_har(content)
        elif format_type == ContractFormat.CURL:
            return self._parse_curl(content)
        else:
            return self._parse_custom(content)
    
    def _detect_format(self, content: str, suffix: str) -> ContractFormat:
        """检测契约格式"""
        try:
            data = json.loads(content)
            
            if "openapi" in data or "swagger" in data:
                return ContractFormat.OPENAPI
            elif "info" in data and "item" in data:
                return ContractFormat.POSTMAN
            elif "log" in data and "entries" in data:
                return ContractFormat.HAR
            
        except json.JSONDecodeError:
            pass
        
        if suffix == '.curl' or content.strip().startswith('curl '):
            return ContractFormat.CURL
        
        return ContractFormat.CUSTOM
    
    def _parse_openapi(self, content: str) -> List[APIEndpoint]:
        """解析OpenAPI/Swagger格式"""
        spec = json.loads(content)
        endpoints = []
        
        paths = spec.get('paths', {})
        for path, methods in paths.items():
            for method, details in methods.items():
                if method in ['get', 'post', 'put', 'delete', 'patch', 'head', 'options']:
                    endpoint = APIEndpoint(
                        method=method.upper(),
                        path=path,
                        summary=details.get('summary', ''),
                        description=details.get('description', ''),
                        parameters=details.get('parameters', []),
                        request_body=details.get('requestBody'),
                        responses=details.get('responses', {}),
                        tags=details.get('tags', [])
                    )
                    endpoints.append(endpoint)
        
        return endpoints
    
    def _parse_postman(self, content: str) -> List[APIEndpoint]:
        """解析Postman Collection格式"""
        collection = json.loads(content)
        endpoints = []
        
        def extract_items(items):
            for item in items:
                if 'request' in item:
                    req = item['request']
                    url = req.get('url', {})
                    if isinstance(url, dict):
                        path = url.get('raw', '')
                    else:
                        path = url
                    
                    endpoint = APIEndpoint(
                        method=req.get('method', 'GET').upper(),
                        path=path,
                        summary=item.get('name', ''),
                        description=item.get('description', ''),
                        headers={h['key']: h['value'] for h in req.get('header', [])},
                        tags=item.get('tag', [])
                    )
                    endpoints.append(endpoint)
                
                if 'item' in item:
                    extract_items(item['item'])
        
        extract_items(collection.get('item', []))
        return endpoints
    
    def _parse_har(self, content: str) -> List[APIEndpoint]:
        """解析HAR格式"""
        har = json.loads(content)
        endpoints = []
        
        entries = har.get('log', {}).get('entries', [])
        for entry in entries:
            request = entry.get('request', {})
            url = request.get('url', '')
            
            # 简化URL
            parsed = urllib.parse.urlparse(url)
            path = parsed.path
            
            endpoint = APIEndpoint(
                method=request.get('method', 'GET').upper(),
                path=path,
                headers={h['name']: h['value'] for h in request.get('headers', [])}
            )
            endpoints.append(endpoint)
        
        return endpoints
    
    def _parse_curl(self, content: str) -> List[APIEndpoint]:
        """解析cURL命令"""
        endpoints = []
        lines = content.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('curl '):
                # 简化的cURL解析
                method = 'GET'
                url = ''
                headers = {}
                
                # 提取方法
                if '-X' in line or '--request' in line:
                    match = re.search(r'-[X-]\s+(\w+)', line)
                    if match:
                        method = match.group(1).upper()
                
                # 提取URL
                url_match = re.search(r"['\"](https?://[^'\"]+)['\"]", line)
                if url_match:
                    url = url_match.group(1)
                
                # 提取headers
                header_matches = re.findall(r"-[H-]\s+['\"]([^:]+):\s*([^'\"]+)['\"]", line)
                for key, value in header_matches:
                    headers[key] = value
                
                if url:
                    parsed = urllib.parse.urlparse(url)
                    endpoint = APIEndpoint(
                        method=method,
                        path=parsed.path or '/',
                        headers=headers
                    )
                    endpoints.append(endpoint)
        
        return endpoints
    
    def _parse_custom(self, content: str) -> List[APIEndpoint]:
        """解析自定义格式"""
        try:
            data = json.loads(content)
            if isinstance(data, list):
                return [APIEndpoint(**item) for item in data]
            elif isinstance(data, dict) and 'endpoints' in data:
                return [APIEndpoint(**item) for item in data['endpoints']]
        except json.JSONDecodeError:
            pass
        
        return []


class ContractTester:
    """契约测试执行器"""
    
    def __init__(self, logger: Logger, base_url: str = ""):
        self.logger = logger
        self.base_url = base_url.rstrip('/')
        self.http_client = HTTPClient(logger)
        self.schema_validator = SchemaValidator(logger)
    
    def run_test(self, test: ContractTest) -> TestResult:
        """执行单个契约测试"""
        start_time = time.time()
        
        try:
            # 构建完整URL
            url = f"{self.base_url}{test.endpoint.path}"
            
            self.logger.info(f"Testing: {test.endpoint.method} {url}")
            
            # 合并headers
            headers = {**test.endpoint.headers, **test.headers}
            
            # 发送请求
            status, response_headers, body = self.http_client.request(
                method=test.endpoint.method,
                url=url,
                headers=headers,
                json_data=test.test_data
            )
            
            duration = (time.time() - start_time) * 1000
            
            # 检查状态码
            if status != test.expected_status:
                return TestResult(
                    test_name=test.name,
                    status=TestStatus.FAILED,
                    duration_ms=duration,
                    message=f"Status code mismatch: expected {test.expected_status}, got {status}",
                    actual_response={"status": status, "body": body},
                    expected_response={"status": test.expected_status}
                )
            
            # 验证响应schema
            if test.expected_schema:
                valid, errors = self.schema_validator.validate(body, test.expected_schema)
                if not valid:
                    return TestResult(
                        test_name=test.name,
                        status=TestStatus.FAILED,
                        duration_ms=duration,
                        message=f"Schema validation failed: {'; '.join(errors)}",
                        actual_response={"status": status, "body": body},
                        expected_response=test.expected_schema,
                        diff_details=errors
                    )
            
            return TestResult(
                test_name=test.name,
                status=TestStatus.PASSED,
                duration_ms=duration,
                message=f"Test passed - Status: {status}, Duration: {duration:.2f}ms",
                actual_response={"status": status, "body": body}
            )
        
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            return TestResult(
                test_name=test.name,
                status=TestStatus.ERROR,
                duration_ms=duration,
                message=f"Test error: {str(e)}"
            )
    
    def run_tests(self, tests: List[ContractTest]) -> ContractReport:
        """执行多个契约测试"""
        start_time = datetime.now().isoformat()
        results = []
        
        passed = failed = skipped = errors = 0
        
        for i, test in enumerate(tests, 1):
            self.logger.info(f"\n[{i}/{len(tests)}] Running: {test.name}")
            result = self.run_test(test)
            results.append(result)
            
            if result.status == TestStatus.PASSED:
                passed += 1
                self.logger.info(f"✅ {test.name} - PASSED ({result.duration_ms:.2f}ms)")
            elif result.status == TestStatus.FAILED:
                failed += 1
                self.logger.error(f"❌ {test.name} - FAILED: {result.message}")
            elif result.status == TestStatus.SKIPPED:
                skipped += 1
                self.logger.warning(f"⏭️ {test.name} - SKIPPED")
            else:
                errors += 1
                self.logger.error(f"💥 {test.name} - ERROR: {result.message}")
        
        end_time = datetime.now().isoformat()
        
        return ContractReport(
            title="API Contract Test Report",
            start_time=start_time,
            end_time=end_time,
            total_tests=len(tests),
            passed=passed,
            failed=failed,
            skipped=skipped,
            errors=errors,
            results=results,
            summary={
                "success_rate": f"{(passed / len(tests) * 100):.1f}%" if tests else "0%",
                "total_duration_ms": sum(r.duration_ms for r in results),
                "avg_duration_ms": sum(r.duration_ms for r in results) / len(results) if results else 0
            }
        )


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
    
    def generate_console_report(self, report: ContractReport) -> str:
        """生成控制台报告"""
        lines = []
        lines.append("=" * 80)
        lines.append(f"📊 {report.title}")
        lines.append("=" * 80)
        lines.append(f"⏰ Start Time: {report.start_time}")
        lines.append(f"🏁 End Time: {report.end_time}")
        lines.append("")
        lines.append("📈 Summary:")
        lines.append(f"  Total Tests: {report.total_tests}")
        lines.append(f"  ✅ Passed: {report.passed}")
        lines.append(f"  ❌ Failed: {report.failed}")
        lines.append(f"  ⏭️ Skipped: {report.skipped}")
        lines.append(f"  💥 Errors: {report.errors}")
        lines.append(f"  📊 Success Rate: {report.summary.get('success_rate', 'N/A')}")
        lines.append(f"  ⏱️ Total Duration: {report.summary.get('total_duration_ms', 0):.2f}ms")
        lines.append(f"  ⏱️ Avg Duration: {report.summary.get('avg_duration_ms', 0):.2f}ms")
        lines.append("")
        
        if report.results:
            lines.append("📋 Detailed Results:")
            lines.append("-" * 80)
            for result in report.results:
                status_icon = "✅" if result.status == TestStatus.PASSED else "❌"
                lines.append(f"{status_icon} {result.test_name}")
                lines.append(f"   Status: {result.status.value}")
                lines.append(f"   Duration: {result.duration_ms:.2f}ms")
                lines.append(f"   Message: {result.message}")
                if result.diff_details:
                    lines.append(f"   Diff: {'; '.join(result.diff_details[:3])}")
                lines.append("")
        
        lines.append("=" * 80)
        return "\n".join(lines)
    
    def generate_json_report(self, report: ContractReport) -> str:
        """生成JSON报告"""
        data = {
            "title": report.title,
            "start_time": report.start_time,
            "end_time": report.end_time,
            "summary": {
                "total_tests": report.total_tests,
                "passed": report.passed,
                "failed": report.failed,
                "skipped": report.skipped,
                "errors": report.errors,
                **report.summary
            },
            "results": [
                {
                    "test_name": r.test_name,
                    "status": r.status.value,
                    "duration_ms": r.duration_ms,
                    "message": r.message,
                    "timestamp": r.timestamp,
                    "diff_details": r.diff_details
                }
                for r in report.results
            ]
        }
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    def generate_html_report(self, report: ContractReport) -> str:
        """生成HTML报告"""
        success_rate = report.summary.get('success_rate', '0%')
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{report.title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 40px 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 24px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }}
        .stat-card:hover {{ transform: translateY(-4px); }}
        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{ color: #666; margin-top: 8px; }}
        .results {{
            padding: 40px;
        }}
        .results h2 {{
            margin-bottom: 24px;
            color: #333;
        }}
        .result-item {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 16px;
            border-left: 4px solid #ddd;
        }}
        .result-item.passed {{ border-left-color: #28a745; }}
        .result-item.failed {{ border-left-color: #dc3545; }}
        .result-item.error {{ border-left-color: #ffc107; }}
        .result-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        .result-name {{ font-weight: 600; color: #333; }}
        .result-status {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 500;
        }}
        .result-status.passed {{ background: #d4edda; color: #155724; }}
        .result-status.failed {{ background: #f8d7da; color: #721c24; }}
        .result-status.error {{ background: #fff3cd; color: #856404; }}
        .result-meta {{ color: #666; font-size: 0.9em; }}
        .footer {{
            padding: 20px 40px;
            background: #f8f9fa;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔧 APIContract-Forge</h1>
            <p>{report.title}</p>
            <p style="margin-top: 10px;">{report.start_time} ~ {report.end_time}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{report.total_tests}</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #28a745;">{report.passed}</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #dc3545;">{report.failed}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #856404;">{report.errors}</div>
                <div class="stat-label">Errors</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" style="color: #667eea;">{success_rate}</div>
                <div class="stat-label">Success Rate</div>
            </div>
        </div>
        
        <div class="results">
            <h2>📋 Test Results</h2>
"""
        
        for result in report.results:
            status_class = "passed" if result.status == TestStatus.PASSED else ("failed" if result.status == TestStatus.FAILED else "error")
            html += f"""
            <div class="result-item {status_class}">
                <div class="result-header">
                    <span class="result-name">{result.test_name}</span>
                    <span class="result-status {status_class}">{result.status.value}</span>
                </div>
                <div class="result-meta">
                    ⏱️ {result.duration_ms:.2f}ms | {result.message[:100]}{'...' if len(result.message) > 100 else ''}
                </div>
            </div>
"""
        
        html += f"""
        </div>
        
        <div class="footer">
            Generated by APIContract-Forge v1.0.0 | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    def generate_markdown_report(self, report: ContractReport) -> str:
        """生成Markdown报告"""
        lines = []
        lines.append(f"# 🔧 {report.title}")
        lines.append("")
        lines.append(f"**Test Period:** {report.start_time} ~ {report.end_time}")
        lines.append("")
        lines.append("## 📊 Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Tests | {report.total_tests} |")
        lines.append(f"| ✅ Passed | {report.passed} |")
        lines.append(f"| ❌ Failed | {report.failed} |")
        lines.append(f"| ⏭️ Skipped | {report.skipped} |")
        lines.append(f"| 💥 Errors | {report.errors} |")
        lines.append(f"| 📊 Success Rate | {report.summary.get('success_rate', 'N/A')} |")
        lines.append(f"| ⏱️ Total Duration | {report.summary.get('total_duration_ms', 0):.2f}ms |")
        lines.append("")
        lines.append("## 📋 Detailed Results")
        lines.append("")
        
        for result in report.results:
            icon = "✅" if result.status == TestStatus.PASSED else ("❌" if result.status == TestStatus.FAILED else "💥")
            lines.append(f"### {icon} {result.test_name}")
            lines.append("")
            lines.append(f"- **Status:** {result.status.value}")
            lines.append(f"- **Duration:** {result.duration_ms:.2f}ms")
            lines.append(f"- **Message:** {result.message}")
            if result.diff_details:
                lines.append(f"- **Diff:** {'; '.join(result.diff_details[:3])}")
            lines.append("")
        
        lines.append("---")
        lines.append(f"*Generated by APIContract-Forge v1.0.0*")
        
        return "\n".join(lines)


class APIDocumentGenerator:
    """API文档生成器"""
    
    def __init__(self, logger: Logger):
        self.logger = logger
    
    def generate_openapi(self, endpoints: List[APIEndpoint], title: str = "API", version: str = "1.0.0") -> Dict:
        """生成OpenAPI文档"""
        openapi = {
            "openapi": "3.0.0",
            "info": {
                "title": title,
                "version": version,
                "description": f"Generated by APIContract-Forge on {datetime.now().isoformat()}"
            },
            "paths": {}
        }
        
        for endpoint in endpoints:
            path = endpoint.path
            if path not in openapi["paths"]:
                openapi["paths"][path] = {}
            
            method = endpoint.method.lower()
            openapi["paths"][path][method] = {
                "summary": endpoint.summary or f"{endpoint.method} {endpoint.path}",
                "description": endpoint.description,
                "parameters": endpoint.parameters,
                "tags": endpoint.tags,
                "responses": endpoint.responses
            }
            
            if endpoint.request_body:
                openapi["paths"][path][method]["requestBody"] = endpoint.request_body
        
        return openapi
    
    def generate_markdown_docs(self, endpoints: List[APIEndpoint], title: str = "API Documentation") -> str:
        """生成Markdown文档"""
        lines = []
        lines.append(f"# {title}")
        lines.append("")
        lines.append(f"*Generated by APIContract-Forge on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")
        
        # 目录
        lines.append("## 📑 Table of Contents")
        lines.append("")
        for i, endpoint in enumerate(endpoints, 1):
            method = endpoint.method.upper()
            anchor = f"{method}-{endpoint.path.replace('/', '-')}"
            lines.append(f"{i}. [{method} {endpoint.path}](#{anchor})")
        lines.append("")
        
        # 端点详情
        for endpoint in endpoints:
            method = endpoint.method.upper()
            anchor = f"{method}-{endpoint.path.replace('/', '-')}"
            lines.append(f"## {method} {endpoint.path}")
            lines.append(f"<a id='{anchor}'></a>")
            lines.append("")
            
            if endpoint.summary:
                lines.append(f"**{endpoint.summary}**")
                lines.append("")
            
            if endpoint.description:
                lines.append(endpoint.description)
                lines.append("")
            
            if endpoint.tags:
                lines.append(f"**Tags:** {', '.join(endpoint.tags)}")
                lines.append("")
            
            if endpoint.parameters:
                lines.append("### Parameters")
                lines.append("")
                lines.append("| Name | In | Type | Required | Description |")
                lines.append("|------|-----|------|----------|-------------|")
                for param in endpoint.parameters:
                    name = param.get('name', '')
                    param_in = param.get('in', '')
                    param_type = param.get('schema', {}).get('type', 'string')
                    required = 'Yes' if param.get('required') else 'No'
                    desc = param.get('description', '')
                    lines.append(f"| {name} | {param_in} | {param_type} | {required} | {desc} |")
                lines.append("")
            
            if endpoint.request_body:
                lines.append("### Request Body")
                lines.append("")
                lines.append("```json")
                content = endpoint.request_body.get('content', {})
                if 'application/json' in content:
                    schema = content['application/json'].get('schema', {})
                    lines.append(json.dumps(schema, indent=2, ensure_ascii=False))
                lines.append("```")
                lines.append("")
            
            if endpoint.responses:
                lines.append("### Responses")
                lines.append("")
                for status_code, response in endpoint.responses.items():
                    desc = response.get('description', '')
                    lines.append(f"**{status_code}** - {desc}")
                    lines.append("")
                    if 'content' in response:
                        lines.append("```json")
                        content = response['content']
                        if 'application/json' in content:
                            schema = content['application/json'].get('schema', {})
                            lines.append(json.dumps(schema, indent=2, ensure_ascii=False))
                        lines.append("```")
                        lines.append("")
            
            lines.append("---")
            lines.append("")
        
        return "\n".join(lines)


class CLI:
    """命令行界面"""
    
    def __init__(self):
        self.logger = Logger(use_colors=True)
        self.parser = ContractParser(self.logger)
        self.tester = None
        self.report_gen = ReportGenerator(self.logger)
        self.doc_gen = APIDocumentGenerator(self.logger)
    
    def run(self):
        """运行CLI"""
        args = self._parse_args()
        
        if args.verbose:
            self.logger.level = LogLevel.DEBUG
        
        try:
            if args.command == "test":
                self._cmd_test(args)
            elif args.command == "validate":
                self._cmd_validate(args)
            elif args.command == "docs":
                self._cmd_docs(args)
            elif args.command == "convert":
                self._cmd_convert(args)
            else:
                self._show_help()
        
        except Exception as e:
            self.logger.error(f"Command failed: {str(e)}")
            sys.exit(1)
    
    def _parse_args(self):
        """解析命令行参数"""
        parser = argparse.ArgumentParser(
            prog="apicontract-forge",
            description="🔧 APIContract-Forge - Lightweight API Contract Testing & Documentation Sync Engine",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s test -c contract.json -u https://api.example.com
  %(prog)s validate -c contract.json
  %(prog)s docs -c contract.json -o api-docs.md
  %(prog)s convert -c postman.json -f openapi -o openapi.json
            """
        )
        
        parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")
        parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
        
        subparsers = parser.add_subparsers(dest="command", help="Available commands")
        
        # test command
        test_parser = subparsers.add_parser("test", help="Run contract tests")
        test_parser.add_argument("-c", "--contract", required=True, help="Contract file path")
        test_parser.add_argument("-u", "--url", required=True, help="Base URL for testing")
        test_parser.add_argument("-o", "--output", help="Output file for report")
        test_parser.add_argument("-f", "--format", choices=["console", "json", "html", "markdown"], 
                                default="console", help="Report format")
        
        # validate command
        validate_parser = subparsers.add_parser("validate", help="Validate contract file")
        validate_parser.add_argument("-c", "--contract", required=True, help="Contract file path")
        
        # docs command
        docs_parser = subparsers.add_parser("docs", help="Generate API documentation")
        docs_parser.add_argument("-c", "--contract", required=True, help="Contract file path")
        docs_parser.add_argument("-o", "--output", required=True, help="Output file path")
        docs_parser.add_argument("-f", "--format", choices=["openapi", "markdown"], 
                                default="markdown", help="Documentation format")
        
        # convert command
        convert_parser = subparsers.add_parser("convert", help="Convert contract format")
        convert_parser.add_argument("-c", "--contract", required=True, help="Input contract file")
        convert_parser.add_argument("-f", "--format", required=True, 
                                   choices=["openapi", "postman"], help="Target format")
        convert_parser.add_argument("-o", "--output", required=True, help="Output file path")
        
        return parser.parse_args()
    
    def _cmd_test(self, args):
        """执行测试命令"""
        self.logger.info(f"Loading contract from: {args.contract}")
        endpoints = self.parser.parse(args.contract)
        self.logger.info(f"Found {len(endpoints)} endpoints")
        
        self.tester = ContractTester(self.logger, args.url)
        
        # 创建测试用例
        tests = []
        for i, endpoint in enumerate(endpoints):
            # 从responses中找一个成功的状态码
            expected_status = 200
            for code in endpoint.responses.keys():
                if isinstance(code, int) and 200 <= code < 300:
                    expected_status = code
                    break
            
            # 获取响应schema
            expected_schema = None
            if expected_status in endpoint.responses:
                response = endpoint.responses[expected_status]
                if 'content' in response and 'application/json' in response['content']:
                    expected_schema = response['content']['application/json'].get('schema')
            
            test = ContractTest(
                name=f"{endpoint.method} {endpoint.path}",
                endpoint=endpoint,
                expected_status=expected_status,
                expected_schema=expected_schema
            )
            tests.append(test)
        
        self.logger.info(f"Running {len(tests)} tests against {args.url}")
        report = self.tester.run_tests(tests)
        
        # 生成报告
        if args.format == "console":
            output = self.report_gen.generate_console_report(report)
            print(output)
        elif args.format == "json":
            output = self.report_gen.generate_json_report(report)
            if args.output:
                Path(args.output).write_text(output, encoding='utf-8')
                self.logger.info(f"Report saved to: {args.output}")
            else:
                print(output)
        elif args.format == "html":
            output = self.report_gen.generate_html_report(report)
            if args.output:
                Path(args.output).write_text(output, encoding='utf-8')
                self.logger.info(f"Report saved to: {args.output}")
            else:
                print(output)
        elif args.format == "markdown":
            output = self.report_gen.generate_markdown_report(report)
            if args.output:
                Path(args.output).write_text(output, encoding='utf-8')
                self.logger.info(f"Report saved to: {args.output}")
            else:
                print(output)
        
        # 返回码
        if report.failed > 0 or report.errors > 0:
            sys.exit(1)
    
    def _cmd_validate(self, args):
        """执行验证命令"""
        self.logger.info(f"Validating contract: {args.contract}")
        
        try:
            endpoints = self.parser.parse(args.contract)
            self.logger.info(f"✅ Contract is valid! Found {len(endpoints)} endpoints")
            
            print("\n📋 Endpoints:")
            for endpoint in endpoints:
                print(f"  {endpoint.method:6} {endpoint.path}")
            
        except Exception as e:
            self.logger.error(f"❌ Contract validation failed: {str(e)}")
            sys.exit(1)
    
    def _cmd_docs(self, args):
        """执行文档生成命令"""
        self.logger.info(f"Generating documentation from: {args.contract}")
        endpoints = self.parser.parse(args.contract)
        
        if args.format == "openapi":
            docs = self.doc_gen.generate_openapi(endpoints)
            output = json.dumps(docs, indent=2, ensure_ascii=False)
        else:
            output = self.doc_gen.generate_markdown_docs(endpoints)
        
        Path(args.output).write_text(output, encoding='utf-8')
        self.logger.info(f"✅ Documentation saved to: {args.output}")
    
    def _cmd_convert(self, args):
        """执行格式转换命令"""
        self.logger.info(f"Converting {args.contract} to {args.format}")
        endpoints = self.parser.parse(args.contract)
        
        if args.format == "openapi":
            output = json.dumps(self.doc_gen.generate_openapi(endpoints), indent=2, ensure_ascii=False)
        else:
            # Postman格式
            postman = {
                "info": {
                    "name": "Converted Collection",
                    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
                },
                "item": [
                    {
                        "name": f"{ep.method} {ep.path}",
                        "request": {
                            "method": ep.method,
                            "url": ep.path,
                            "header": [{"key": k, "value": v} for k, v in ep.headers.items()]
                        }
                    }
                    for ep in endpoints
                ]
            }
            output = json.dumps(postman, indent=2, ensure_ascii=False)
        
        Path(args.output).write_text(output, encoding='utf-8')
        self.logger.info(f"✅ Converted file saved to: {args.output}")
    
    def _show_help(self):
        """显示帮助信息"""
        print("""
🔧 APIContract-Forge v1.0.0
Lightweight API Contract Testing & Documentation Sync Engine

Usage: apicontract-forge <command> [options]

Commands:
  test       Run contract tests
  validate   Validate contract file
  docs       Generate API documentation
  convert    Convert contract format

Use 'apicontract-forge <command> --help' for more information.
        """)


def main():
    """主入口"""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
