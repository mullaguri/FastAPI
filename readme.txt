################################################################

Direct Installation from UV

Install uv:

	 -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
	
Verify: 
	uv --version
	
Install Python via uv: 
	uv python install 3.12
	
Verify Python Installation:
	uv python list
	uv python --version


Create Venv: Go to project directory : this makes it clear to use env and manage it like deleting or activating directy from vscode terminal
	uv venv
	
	if want to give name to venv: here name is fastapienv
		uv venv fastapienv
		
Activate venv:
	.venv\Scripts\activate

Delete and Remove venv
   deactivate; Remove-Item -Recurse -Force .venv
   

Now Set venv to VS Code:
  From project Directory: code . --> opens the vs code 
  
	## Step 2 — Select Interpreter
	1. Press **Ctrl + Shift + P**
	2. Type **"Python: Select Interpreter"** → click it
	3. Look for:
	```
	Python 3.12.x from .venv
	```
	4. Click it
	
Managing venv libraries:
=======================
	1. Install any package
		uv pip install fastapi
	2. List uv packages
		uv pip list
	3. Uninstall packages
		uv pip uninstall fastapi   #ONE PACKAGE AT A TIME
		uv pip uninstall fastapi requests numpy  # MULTIPLE PACKAGES AT A TIME
		
		
## Fast API: 
================ 
	 
	uv pip install fastapi uvicorn

	# fastapi — the framework
	# uvicorn — ASGI server to run the app
	

	Database:
	uv pip install sqlalchemy alembic psycopg2-binary  # PostgreSQL
	uv pip install sqlalchemy alembic aiosqlite        # SQLite

	Data Validation:
	uv pip install pydantic pydantic-settings

	Authentication:
	uv pip install python-jose passlib bcrypt python-multipart

	HTTP Requests:
	uv pip install httpx requests

	Environment Variables:
	uv pip install python-dotenv

	Install Everything at Once
	uv pip install fastapi uvicorn sqlalchemy alembic pydantic pydantic-settings python-jose passlib bcrypt python-multipart httpx python-dotenv
    
	
Run Fast API Service: student.py file has service implementation i.e app = FastAPI()
	uvicorn student:app --reload
	
	sqlalchemy --> Database ORM package
	




