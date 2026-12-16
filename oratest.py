import os
import subprocess
import getpass
from pathlib import Path
from datetime import datetime

# ==========================================
# Oracle 접속 설정
# ==========================================
DB_USER = "username"
DB_PASSWORD = getpass.getpass("Oracle Password: ")
TNS_ALIAS = "MYDB"
TNS_ADMIN = "/opt/oracle/network/admin"

# ==========================================
# SQL Query 설정
# ==========================================
QUERY = """
SELECT *
FROM EMPLOYEES
"""

# ==========================================
# CSV 저장 경로
# ==========================================
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

output_dir = Path("./output").resolve()
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / f"oracle_export_{timestamp}.csv"

# 환경변수 설정
env = os.environ.copy()
env["TNS_ADMIN"] = TNS_ADMIN
env["NLS_LANG"] = "AMERICAN_AMERICA.AL32UTF8"

# SQL*Plus 실행 명령
sql_script = f"""
WHENEVER OSERROR EXIT FAILURE
WHENEVER SQLERROR EXIT FAILURE

CONNECT {DB_USER}/"{DB_PASSWORD}"@{TNS_ALIAS}

SET ECHO OFF
SET FEEDBACK OFF
SET VERIFY OFF
SET HEADING ON
SET MARKUP CSV ON DELIMITER , QUOTE ON

SPOOL "{output_file}"

{QUERY.strip().rstrip(";")};

SPOOL OFF
EXIT SUCCESS
"""

# ==========================================
# SQL*Plus 실행
# ==========================================
try:
    result = subprocess.run(
        ["sqlplus", "-S", "-L", "/nolog"],
        input=sql_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=300
    )

    if result.returncode != 0:
        print("[ERROR] SQL 실행 실패")
        print(result.stdout)
        print(result.stderr)
        output_file.unlink(missing_ok=True)

    elif not output_file.exists():
        print("[ERROR] CSV 파일 생성 실패")

    else:
        print("[SUCCESS] 데이터 추출 완료")
        print(f"File: {output_file}")
        print(f"Size: {output_file.stat().st_size} bytes")

except FileNotFoundError:
    print("[ERROR] SQL*Plus 설치 또는 PATH 확인 필요")

except subprocess.TimeoutExpired:
    output_file.unlink(missing_ok=True)
    print("[ERROR] SQL 실행 시간 초과")