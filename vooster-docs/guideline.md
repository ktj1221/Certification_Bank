```markdown
# Certification Question Generation Site - Code Guidelines

## 1. Project Overview

This document outlines the coding standards for the Certification Question Generation Site. The project uses Vue3 for the frontend, Python (FastAPI or Flask) for the backend, PostgreSQL for the database, and is deployed in a closed-network Kubernetes environment.  Key architectural decisions include a component-based frontend, RESTful API backend, and asynchronous task processing using Celery.

## 2. Core Principles

*   **Maintainability:** Write code that is easy to understand, modify, and extend.
*   **Readability:** Code should be clear, concise, and well-documented.
*   **Testability:** Design code that can be easily tested with automated tests.
*   **Performance:** Write efficient code that minimizes resource usage.
*   **Security:**  Prioritize secure coding practices to protect user data.

## 3. Language-Specific Guidelines

### 3.1. Vue3 (Frontend)

#### 3.1.1. File Organization and Directory Structure

Follow the structure defined in the TRD:

```
/frontend/
├── src/
│   ├── components/           # Reusable UI components
│   ├── views/                # Page-level components
│   ├── router/               # Route configurations
│   ├── store/                # Vuex/Pinia store
│   ├── App.vue               # Root component
│   └── main.js               # Entry point
├── public/                # Static assets
├── package.json            # Dependencies
└── vue.config.js           # Vue CLI configuration
```

#### 3.1.2. Import/Dependency Management

*   **MUST** use `npm` or `yarn` for dependency management.
*   **MUST** declare all dependencies in `package.json`.
*   **MUST** use explicit imports. Avoid wildcard imports.
*   **MUST** keep dependencies up-to-date with regular audits and updates.

#### 3.1.3. Error Handling Patterns

*   **MUST** use `try...catch` blocks for handling potential errors in asynchronous operations (e.g., API calls).
*   **MUST** provide informative error messages to the user.
*   **MUST** log errors to the console or a logging service for debugging.

### 3.2. Python (Backend - FastAPI/Flask)

#### 3.2.1. File Organization and Directory Structure

Follow the structure defined in the TRD:

```
/backend/
├── app/
│   ├── api/                # API endpoint definitions
│   ├── models/             # Database models
│   ├── schemas/            # Data schemas (Pydantic for FastAPI)
│   ├── services/           # Business logic
│   ├── utils/              # Utility functions
│   ├── database.py         # Database connection
│   └── main.py             # FastAPI/Flask application
├── requirements.txt        # Dependencies
└── Dockerfile              # Docker configuration
```

#### 3.2.2. Import/Dependency Management

*   **MUST** use `pip` for dependency management.
*   **MUST** declare all dependencies in `requirements.txt`.
*   **MUST** use virtual environments (e.g., `venv`) to isolate project dependencies.
*   **MUST** use explicit imports. Avoid wildcard imports.

#### 3.2.3. Error Handling Patterns

*   **MUST** use `try...except` blocks for handling potential errors.
*   **MUST** use custom exception classes for specific error scenarios.
*   **MUST** log errors using the `logging` module.
*   **MUST** return appropriate HTTP status codes and error messages in API responses.

## 4. Code Style Rules

### 4.1. MUST Follow:

*   **Naming Conventions:**
    *   **Variables:** Use descriptive, camelCase names (e.g., `userName`, `totalCount`).
    *   **Functions:** Use descriptive, camelCase names (e.g., `getUserData`, `calculateTotal`).
    *   **Classes:** Use PascalCase names (e.g., `UserData`, `TotalCalculator`).
    *   **Constants:** Use UPPER_SNAKE_CASE names (e.g., `MAX_RETRIES`, `DEFAULT_TIMEOUT`).
    *   **Vue Components:** PascalCase names (e.g., `MyComponent`, `UserProfile`).
    *   **Python Modules/Files:** lowercase with underscores (e.g., `user_service.py`, `data_models.py`).
    *   Rationale: Consistent naming improves readability and maintainability.

*   **Code Formatting:**
    *   **Indentation:** Use 4 spaces for indentation in both Vue and Python.
    *   **Line Length:** Limit lines to 120 characters.
    *   **Spacing:** Use consistent spacing around operators, commas, and colons.
    *   **Vue Templates:** Use consistent formatting for HTML and Vue directives.
    *   Rationale: Consistent formatting enhances readability and reduces visual clutter. Use linters and formatters (e.g., ESLint, Prettier, Black) to enforce these rules.

*   **Comments:**
    *   **MUST** write clear and concise comments to explain complex logic or non-obvious code.
    *   **MUST** use JSDoc-style comments for Vue components and functions.
    *   **MUST** use docstrings for Python functions and classes.
    *   Rationale: Comments improve code understanding and maintainability.

*   **Vue Component Structure:**
    *   **MUST** organize Vue components using the following structure: `template`, `script`, `style` (scoped if applicable).
    *   **MUST** use props for passing data to components.
    *   **MUST** use events for communicating from components to parent components.
    *   Rationale: Consistent component structure improves readability and maintainability.

*   **Python Function Design:**
    *   **MUST** write small, focused functions that perform a single task.
    *   **MUST** use type hints for function arguments and return values.
    *   **MUST** avoid side effects in functions.
    *   Rationale: Small, focused functions are easier to understand, test, and reuse. Type hints improve code clarity and help prevent errors.

*   **API Design (Backend):**
    *   **MUST** follow RESTful principles.
    *   **MUST** use appropriate HTTP methods (GET, POST, PUT, DELETE).
    *   **MUST** return appropriate HTTP status codes.
    *   **MUST** use JSON for request and response bodies.
    *   **MUST** document API endpoints using OpenAPI/Swagger.
    *   Rationale: RESTful APIs are well-defined and easy to integrate with.

### 4.2. MUST NOT Do:

*   **Global Variables:**
    *   **MUST NOT** use global variables. Use dependency injection or state management solutions (Vuex/Pinia) instead.
    *   Rationale: Global variables can lead to unexpected side effects and make code difficult to reason about.

*   **Nested Callbacks/Promises:**
    *   **MUST NOT** use deeply nested callbacks or promises (callback hell). Use `async/await` syntax instead.
    *   Rationale: Nested callbacks make code difficult to read and debug.

*   **Hardcoded Values:**
    *   **MUST NOT** hardcode values directly in the code. Use configuration files or environment variables instead.
    *   Rationale: Hardcoded values make code less flexible and harder to configure.

*   **Ignoring Errors:**
    *   **MUST NOT** ignore errors. Always handle errors gracefully and log them for debugging.
    *   Rationale: Ignoring errors can lead to unexpected behavior and make it difficult to diagnose problems.

*   **Over-Engineering:**
    *   **MUST NOT** over-engineer solutions. Keep the code as simple as possible while still meeting the requirements.
    *   Rationale: Over-engineering can lead to unnecessary complexity and make code harder to maintain.

*   **Direct Database Access in Vue Components:**
    *   **MUST NOT** directly access the database from Vue components. All database interactions should be handled by the backend API.
    *   Rationale: Maintains separation of concerns and prevents security vulnerabilities.

*   **Complex Business Logic in API Endpoints:**
    *   **MUST NOT** implement complex business logic directly within API endpoint handlers.  Move complex logic to service classes/functions.
    *   Rationale: Promotes code reusability and testability.

*   **Unnecessary Comments:**
    *   **MUST NOT** include comments that simply restate the code. Comments should explain *why* the code is doing something, not *what* it's doing.
    *   Rationale: Cluttering the code with obvious comments reduces readability.

## 5. Architecture Patterns

### 5.1. Component/Module Structure Guidelines

*   **Vue Components:**
    *   **Presentational Components:** Focus on rendering data and handling user interactions. Should be reusable and stateless.
    *   **Container Components:** Fetch data and manage state for presentational components.
*   **Python Modules:**
    *   **API Modules:** Define API endpoints and handle request/response processing.
    *   **Service Modules:** Implement business logic.
    *   **Model Modules:** Define data models (database tables).
    *   **Schema Modules:** Define data validation schemas.

### 5.2. Data Flow Patterns

*   **Frontend (Vue):**
    *   User interaction -> Component event -> Vuex/Pinia action -> API call -> Backend -> Data update -> Component re-render.
*   **Backend (Python):**
    *   API endpoint -> Service function -> Database interaction -> Response.

### 5.3. State Management Conventions

*   **Vuex/Pinia:**
    *   **MUST** use a centralized state management solution for managing application state (e.g., user authentication, application settings).
    *   **MUST** define clear actions, mutations, and getters for managing state.
    *   **MUST** avoid mutating state directly. Use mutations instead.

### 5.4. API Design Standards

*   **RESTful API:**
    *   Use nouns to represent resources (e.g., `/users`, `/questions`).
    *   Use HTTP methods to perform actions on resources (GET, POST, PUT, DELETE).
    *   Use appropriate HTTP status codes to indicate success or failure.
*   **JSON:**
    *   Use JSON for request and response bodies.
    *   Use consistent naming conventions for JSON keys.
*   **Versioning:**
    *   Use API versioning to maintain backward compatibility (e.g., `/api/v1/users`).

## Example Code Snippets

```vue
// MUST: Example of a well-structured Vue component
// Explanation: Clear separation of template, script, and style.  Uses props for input and emits events for output.
<template>
  <div>
    <h1>{{ title }}</h1>
    <p>{{ content }}</p>
    <button @click="emitEvent">Click Me</button>
  </div>
</template>

<script>
export default {
  props: {
    title: {
      type: String,
      required: true
    },
    content: {
      type: String,
      default: ''
    }
  },
  methods: {
    emitEvent() {
      this.$emit('my-event');
    }
  }
};
</script>

<style scoped>
h1 {
  color: blue;
}
</style>
```

```vue
// MUST NOT: Example of a Vue component with direct database access
// Explanation: Vue components should not directly access the database. This violates separation of concerns and creates security risks.
<template>
  <div>{{ userData }}</div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      userData: null
    };
  },
  mounted() {
    // BAD: Directly accessing the database from the frontend
    axios.get('/api/users/123')
      .then(response => {
        this.userData = response.data;
      })
      .catch(error => {
        console.error(error);
      });
  }
};
</script>
```

```python
# MUST: Example of a well-structured Python function with type hints and docstring
# Explanation: Clear type hints, docstring explaining the function's purpose, and error handling.
from typing import List, Dict

def get_user_data(user_id: int) -> Dict:
    """
    Retrieves user data from the database.

    Args:
        user_id: The ID of the user.

    Returns:
        A dictionary containing the user's data.

    Raises:
        ValueError: If the user ID is invalid.
        Exception: If there is an error retrieving the data.
    """
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("Invalid user ID")

    try:
        # Simulate database query
        user_data = {"id": user_id, "name": "John Doe", "email": "john.doe@example.com"}
        return user_data
    except Exception as e:
        print(f"Error retrieving user data: {e}")
        raise

```

```python
# MUST NOT: Example of a Python function with excessive complexity and no error handling
# Explanation: Lacks type hints, docstring, and error handling. The logic is also overly complex.
def process_data(data):
    result = []
    for item in data:
        if item['value'] > 10:
            processed_value = item['value'] * 2
            if processed_value < 100:
                result.append(processed_value)
    return result
```
