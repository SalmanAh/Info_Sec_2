@echo off
REM Setup script for SecureChat (Windows)

echo [*] Setting up SecureChat environment...

REM Create virtual environment
python -m venv .venv
call .venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt

REM Copy environment file
copy .env.example .env

echo [+] Environment setup complete!
echo.
echo Next steps:
echo 1. Start MySQL (or use Docker): docker run -d --name securechat-db -e MYSQL_ROOT_PASSWORD=rootpass -e MYSQL_DATABASE=securechat -e MYSQL_USER=scuser -e MYSQL_PASSWORD=scpass -p 3306:3306 mysql:8
echo 2. Initialize database: python -m app.storage.db --init
echo 3. Generate CA: python scripts/gen_ca.py
echo 4. Generate server cert: python scripts/gen_cert.py --cn server.local --out certs/server
echo 5. Generate client cert: python scripts/gen_cert.py --cn client.local --out certs/client
echo 6. Run server: python -m app.server
echo 7. Run client (in another terminal): python -m app.client
