<div align="center">

# 🚀 API TestPilot Pro

**轻量级API自动化测试与智能验证引擎**

*Lightweight API Automated Testing & Intelligent Validation Engine CLI*

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen.svg)](https://github.com/gitstq/APITestPilot-Pro)
[![Code Style](https://img.shields.io/badge/code%20style-black-black.svg)](https://github.com/psf/black)

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

## <a name="简体中文"></a>🎉 简体中文

### 项目介绍

**API TestPilot Pro** 是一款专为开发者和测试工程师打造的轻量级API自动化测试与智能验证引擎。它采用纯Python标准库实现，零外部依赖，开箱即用。

**核心价值：**
- 🎯 **契约驱动测试** - 基于OpenAPI/Postman等契约文件自动生成测试用例
- 🔍 **智能Schema验证** - 自动验证响应数据结构，精准定位差异
- 📊 **多格式报告** - 支持Console/JSON/HTML/Markdown多种报告输出
- 📝 **文档同步生成** - 一键生成API文档，保持代码与文档同步
- 🔄 **格式转换** - 支持OpenAPI、Postman、HAR、cURL等多种格式互转

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🎯 **零依赖** | 仅使用Python标准库，无需安装任何第三方包 |
| 📋 **多格式支持** | 支持OpenAPI 3.0、Swagger 2.0、Postman Collection、HAR、cURL |
| 🔍 **Schema验证** | 完整的JSON Schema验证，支持类型检查、必填项、枚举、正则等 |
| 📊 **丰富报告** | Console彩色输出、JSON结构化数据、HTML可视化报告、Markdown文档 |
| 🌐 **HTTP客户端** | 内置HTTP客户端，支持GET/POST/PUT/DELETE/PATCH等方法 |
| 📝 **文档生成** | 自动生成OpenAPI规范或Markdown格式的API文档 |
| 🔄 **格式转换** | 在不同API契约格式之间自由转换 |
| 🎨 **美观TUI** | 彩色终端输出，清晰的测试进度和结果展示 |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- 无其他依赖要求

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/APITestPilot-Pro.git
cd APITestPilot-Pro

# 直接运行（推荐）
python3 apicontract_forge.py --help

# 或安装到系统
pip install -e .
apitestpilot --help
```

#### 基础用法

```bash
# 1. 验证契约文件
python3 apicontract_forge.py validate -c examples/sample-contract.json

# 2. 运行契约测试
python3 apicontract_forge.py test -c examples/sample-contract.json -u http://localhost:8080

# 3. 生成API文档
python3 apicontract_forge.py docs -c examples/sample-contract.json -o api-docs.md

# 4. 格式转换
python3 apicontract_forge.py convert -c postman.json -f openapi -o openapi.json
```

### 📖 详细使用指南

#### 命令详解

**test - 运行契约测试**
```bash
python3 apicontract_forge.py test \
  -c examples/sample-contract.json \
  -u http://localhost:8080 \
  -f html \
  -o report.html
```

参数说明：
- `-c, --contract`: 契约文件路径（必需）
- `-u, --url`: 测试目标基础URL（必需）
- `-f, --format`: 报告格式（console/json/html/markdown，默认console）
- `-o, --output`: 输出文件路径（可选）
- `-v, --verbose`: 启用详细输出

**validate - 验证契约文件**
```bash
python3 apicontract_forge.py validate -c contract.json
```

**docs - 生成API文档**
```bash
# 生成Markdown文档
python3 apicontract_forge.py docs -c contract.json -o docs.md -f markdown

# 生成OpenAPI规范
python3 apicontract_forge.py docs -c contract.json -o openapi.json -f openapi
```

**convert - 格式转换**
```bash
python3 apicontract_forge.py convert -c input.json -f openapi -o output.json
```

#### 契约文件示例

```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "Sample API",
    "version": "1.0.0"
  },
  "paths": {
    "/api/users": {
      "get": {
        "summary": "Get all users",
        "responses": {
          "200": {
            "description": "Success",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "data": {"type": "array"},
                    "total": {"type": "integer"}
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

### 💡 设计思路与迭代规划

**设计理念：**
- **简洁优先** - 零依赖设计，降低使用门槛
- **契约驱动** - 以API契约为核心，确保前后端一致性
- **自动化** - 减少重复工作，提升开发和测试效率

**后续迭代计划：**
- [ ] 支持YAML格式契约文件
- [ ] 添加更多认证方式（OAuth2、JWT等）
- [ ] 集成性能测试功能
- [ ] 支持测试用例数据驱动
- [ ] CI/CD集成插件

### 📦 打包与部署

**本地开发：**
```bash
# 安装开发模式
pip install -e .

# 运行测试
python3 -m pytest tests/
```

**打包发布：**
```bash
# 构建分发包
python3 setup.py sdist bdist_wheel

# 上传到PyPI
twine upload dist/*
```

### 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

---

## <a name="繁體中文"></a>🎉 繁體中文

### 專案介紹

**API TestPilot Pro** 是一款專為開發者和測試工程師打造的輕量級API自動化測試與智能驗證引擎。採用純Python標準庫實現，零外部依賴，開箱即用。

**核心價值：**
- 🎯 **契約驅動測試** - 基於OpenAPI/Postman等契約文件自動生成測試用例
- 🔍 **智能Schema驗證** - 自動驗證響應數據結構，精準定位差異
- 📊 **多格式報告** - 支援Console/JSON/HTML/Markdown多種報告輸出
- 📝 **文件同步生成** - 一鍵生成API文件，保持程式碼與文件同步
- 🔄 **格式轉換** - 支援OpenAPI、Postman、HAR、cURL等多種格式互轉

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🎯 **零依賴** | 僅使用Python標準庫，無需安裝任何第三方套件 |
| 📋 **多格式支援** | 支援OpenAPI 3.0、Swagger 2.0、Postman Collection、HAR、cURL |
| 🔍 **Schema驗證** | 完整的JSON Schema驗證，支援型別檢查、必填項、列舉、正規表示式等 |
| 📊 **豐富報告** | Console彩色輸出、JSON結構化數據、HTML可視化報告、Markdown文件 |
| 🌐 **HTTP客戶端** | 內建HTTP客戶端，支援GET/POST/PUT/DELETE/PATCH等方法 |
| 📝 **文件生成** | 自動生成OpenAPI規範或Markdown格式的API文件 |
| 🔄 **格式轉換** | 在不同API契約格式之間自由轉換 |
| 🎨 **美觀TUI** | 彩色終端輸出，清晰的測試進度和結果展示 |

### 🚀 快速開始

#### 環境要求
- Python 3.8 或更高版本
- 無其他依賴要求

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/APITestPilot-Pro.git
cd APITestPilot-Pro

# 直接運行（推薦）
python3 apicontract_forge.py --help

# 或安裝到系統
pip install -e .
apitestpilot --help
```

#### 基礎用法

```bash
# 1. 驗證契約文件
python3 apicontract_forge.py validate -c examples/sample-contract.json

# 2. 運行契約測試
python3 apicontract_forge.py test -c examples/sample-contract.json -u http://localhost:8080

# 3. 生成API文件
python3 apicontract_forge.py docs -c examples/sample-contract.json -o api-docs.md

# 4. 格式轉換
python3 apicontract_forge.py convert -c postman.json -f openapi -o openapi.json
```

### 📖 詳細使用指南

請參考上方简体中文部分的詳細說明。

### 📄 開源協議

本專案採用 [MIT](LICENSE) 協議開源。

---

## <a name="english"></a>🎉 English

### Introduction

**API TestPilot Pro** is a lightweight API automated testing and intelligent validation engine designed for developers and QA engineers. Built with pure Python standard library, zero external dependencies, ready to use out of the box.

**Core Values:**
- 🎯 **Contract-Driven Testing** - Auto-generate test cases from OpenAPI/Postman contract files
- 🔍 **Intelligent Schema Validation** - Automatically validate response data structures with precise diff detection
- 📊 **Multi-Format Reports** - Support Console/JSON/HTML/Markdown report outputs
- 📝 **Doc Sync Generation** - One-click API documentation generation, keeping code and docs in sync
- 🔄 **Format Conversion** - Support mutual conversion between OpenAPI, Postman, HAR, cURL formats

### ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🎯 **Zero Dependencies** | Uses only Python standard library, no third-party packages required |
| 📋 **Multi-Format Support** | Support OpenAPI 3.0, Swagger 2.0, Postman Collection, HAR, cURL |
| 🔍 **Schema Validation** | Complete JSON Schema validation with type checking, required fields, enums, regex |
| 📊 **Rich Reports** | Console colored output, JSON structured data, HTML visual reports, Markdown docs |
| 🌐 **HTTP Client** | Built-in HTTP client supporting GET/POST/PUT/DELETE/PATCH methods |
| 📝 **Doc Generation** | Auto-generate OpenAPI specs or Markdown format API documentation |
| 🔄 **Format Conversion** | Free conversion between different API contract formats |
| 🎨 **Beautiful TUI** | Colored terminal output with clear test progress and results |

### 🚀 Quick Start

#### Requirements
- Python 3.8 or higher
- No other dependencies required

#### Installation

```bash
# Clone repository
git clone https://github.com/gitstq/APITestPilot-Pro.git
cd APITestPilot-Pro

# Run directly (recommended)
python3 apicontract_forge.py --help

# Or install to system
pip install -e .
apitestpilot --help
```

#### Basic Usage

```bash
# 1. Validate contract file
python3 apicontract_forge.py validate -c examples/sample-contract.json

# 2. Run contract tests
python3 apicontract_forge.py test -c examples/sample-contract.json -u http://localhost:8080

# 3. Generate API documentation
python3 apicontract_forge.py docs -c examples/sample-contract.json -o api-docs.md

# 4. Format conversion
python3 apicontract_forge.py convert -c postman.json -f openapi -o openapi.json
```

### 📖 Detailed Usage Guide

#### Command Reference

**test - Run Contract Tests**
```bash
python3 apicontract_forge.py test \
  -c examples/sample-contract.json \
  -u http://localhost:8080 \
  -f html \
  -o report.html
```

Parameters:
- `-c, --contract`: Contract file path (required)
- `-u, --url`: Target base URL for testing (required)
- `-f, --format`: Report format (console/json/html/markdown, default: console)
- `-o, --output`: Output file path (optional)
- `-v, --verbose`: Enable verbose output

**validate - Validate Contract File**
```bash
python3 apicontract_forge.py validate -c contract.json
```

**docs - Generate API Documentation**
```bash
# Generate Markdown documentation
python3 apicontract_forge.py docs -c contract.json -o docs.md -f markdown

# Generate OpenAPI specification
python3 apicontract_forge.py docs -c contract.json -o openapi.json -f openapi
```

**convert - Format Conversion**
```bash
python3 apicontract_forge.py convert -c input.json -f openapi -o output.json
```

### 💡 Design Philosophy & Roadmap

**Design Philosophy:**
- **Simplicity First** - Zero dependency design, lowering the barrier to entry
- **Contract-Driven** - API contract as the core, ensuring frontend-backend consistency
- **Automation** - Reduce repetitive work, improve development and testing efficiency

**Roadmap:**
- [ ] Support YAML format contract files
- [ ] Add more authentication methods (OAuth2, JWT, etc.)
- [ ] Integrate performance testing features
- [ ] Support data-driven test cases
- [ ] CI/CD integration plugins

### 📦 Packaging & Deployment

**Local Development:**
```bash
# Install in development mode
pip install -e .

# Run tests
python3 -m pytest tests/
```

**Build & Publish:**
```bash
# Build distribution packages
python3 setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit Issues and Pull Requests.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Create a Pull Request

### 📄 License

This project is licensed under the [MIT](LICENSE) License.

---

<div align="center">

**Made with ❤️ by API TestPilot Team**

⭐ Star us on GitHub — it motivates us a lot!

</div>
