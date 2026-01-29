# 使用 Python 3.11 作為基礎映像（3.14 可能太新）
FROM python:3.11-slim

# 設定工作目錄
WORKDIR /app

# 設定環境變數
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 安裝系統依賴
RUN apt-get update && apt-get install -y \
    gcc \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# 複製 requirements.txt 並安裝 Python 依賴
COPY requirements.txt /app/
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 複製專案檔案
COPY . /app/

# 收集靜態文件
RUN python manage.py collectstatic --noinput || true

# 暴露端口
EXPOSE 8000

# 預設啟動命令（可被 docker-compose 覆蓋）
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
