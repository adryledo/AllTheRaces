# AllTheRaces

## Project Setup

This project has a backend in Python and a frontend in Vue.js. The backend dependencies are listed in `requirements.txt`, and the frontend can be run using Vite.

### Prerequisites

- Python 3.x
- Node.js and npm

### Backend Setup

1. **Create a virtual environment** (optional but recommended):

    ```sh
    python -m venv alltheraces-env
    ```

2. **Activate the virtual environment**:

    - On Windows:
        ```sh
        alltheraces-env\Scripts\activate
        ```
    - On macOS/Linux:
        ```sh
        source alltheraces-env/bin/activate
        ```

3. **Install the backend dependencies**:

    ```sh
    pip install -r backend/requirements.txt
    ```
    
> **VSCode**: The first 3 steps can be achieved with *Ctrl+Alt+P* and type *Python: Create Environment*

4. **Run the backend server**:

    ```sh
    python backend/main.py
    ```
    > **VSCode**: F5 in main.py

    The backend server will start on `http://127.0.0.1:5000`.

### Frontend Setup

1. **Navigate to the frontend directory**:

    ```sh
    cd frontend
    ```

2. **Install the frontend dependencies**:

    ```sh
    npm install
    ```

3. **Run the frontend development server**:

    ```sh
    npm run dev
    ```
    > **VSCode**: *Ctrl+Alt+P* and "Debug: npm script". This will show the config in *frontend/package.json*

    The frontend server will start on `http://127.0.0.1:3000`.

### Building for Production

1. **Build the frontend**:

    ```sh
    npm run build
    ```

2. **Serve the built frontend**:

    The built frontend files will be in the `frontend/dist` directory. You can serve these files using any static file server.

### Running in Production

1. **Set the environment variable**:

    ```sh
    export FLASK_ENV=production
    ```

2. **Run the backend server**:

    ```sh
    python backend/main.py
    ```

    The backend server will serve the built frontend files from `frontend/dist`.

## Additional Information

- The backend API endpoints are available under `/api`.
- The frontend uses Vue Router for navigation.
- The backend uses Flask for serving the API and rendering templates.

### Note for VS Code Users

If you are using VS Code, you can add the following configuration to your workspace settings to automatically activate the virtual environment:

```json
{
    "python.pythonPath": "alltheraces-env/bin/python"
}