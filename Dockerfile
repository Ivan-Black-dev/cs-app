FROM fedora:40

# Обновление системы
RUN dnf -y update && dnf clean all

# Установка Python и утилит
RUN dnf -y install python3 python3-pip python3-virtualenv gcc && \
    dnf clean all

# Рабочая директория
WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем проект
COPY . .

# Flask env
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

# Открываем порт
EXPOSE 5000

# Запуск
CMD ["flask", "run"]