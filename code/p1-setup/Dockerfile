# 使用 Python 3.10.2 官方基础镜像
FROM python:3.10.2-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 更新包管理器并安装系统依赖
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 升级 pip
RUN pip install --upgrade pip

# 复制 requirements.txt 文件（如果存在）
COPY requirements.txt* ./

# 安装 Python 依赖（如果 requirements.txt 存在）
RUN if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; fi

# 复制项目文件
COPY . .

# 暴露端口（Django 默认端口）
EXPOSE 8000

# 启动命令
CMD ["python", "-c", "print('Python container is running'); import time; time.sleep(3600)"]