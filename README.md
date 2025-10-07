# Recipe Finder

A full-stack web application for managing and searching recipes, built with modern technologies and best practices.

## Features

### Backend (FastAPI + MongoDB)
- **CRUD Operations**: Create, read, update, and delete recipes
- **Advanced Filtering**: Filter by cuisine, difficulty, cooking time, and ingredients
- **Search Functionality**: Full-text search across recipe titles, ingredients, and preparation
- **RESTful API**: Clean, well-documented API endpoints
- **Data Validation**: Comprehensive input validation using Pydantic
- **Database Indexing**: Optimized MongoDB indexes for better performance

### Frontend (React + TypeScript + Ant Design)
- **Modern UI**: Clean, responsive interface using Ant Design components
- **Recipe Management**: Create, edit, view, and delete recipes
- **Advanced Filters**: Interactive filtering system with real-time updates
- **Search**: Instant search functionality
- **Form Validation**: Client-side validation with user-friendly error messages
- **Responsive Design**: Works seamlessly on desktop and mobile devices

### Recipe Attributes
- **Title**: Recipe name (required)
- **Ingredients**: List of ingredients (required)
- **Preparation**: Step-by-step instructions (required)
- **Cooking Time**: Time in minutes (required)
- **Difficulty**: Easy, Medium, or Hard (required)
- **Cuisine**: Type of cuisine (required)
- **Servings**: Number of servings (optional)
- **Tags**: Custom tags for categorization (optional)
- **Image URL**: Link to recipe image (optional)

## Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **MongoDB**: NoSQL database for flexible data storage
- **Motor**: Async MongoDB driver
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server
- **Python 3.11+**: Programming language

### Frontend
- **React 18**: Modern React with hooks
- **TypeScript**: Type-safe JavaScript
- **Ant Design**: Enterprise-class UI components
- **Axios**: HTTP client for API communication
- **React Router**: Client-side routing

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Web server for frontend
- **MongoDB**: Database container

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Using Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recipe-finder
   ```

2. **Configure environment variables (optional)**
   ```bash
   cp docker-compose.env.example .env
   # Edit .env with your custom values if needed
   ```

3. **Start the application**
   ```bash
   # Start basic services (MongoDB, Backend, Frontend)
   docker-compose up -d
   
   # Or start with Keycloak authentication
   docker-compose --profile keycloak up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - MongoDB: localhost:27017
   - Keycloak (if enabled): http://localhost:8080

5. **Stop the application**
   ```bash
   docker-compose down
   ```

### Local Development

#### Backend Setup
```bash
cd recipe
pip install -e .
cp env.example .env
# Edit .env with your MongoDB connection string
uvicorn main:app --reload
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```

#### MongoDB Setup
```bash
# Start MongoDB locally or use Docker
docker run -d -p 27017:27017 --name mongodb mongo:7.0
```

## API Documentation

### Endpoints

#### Recipes
- `GET /api/recipes` - Get all recipes with optional filtering
- `POST /api/recipes` - Create a new recipe
- `GET /api/recipes/{id}` - Get a specific recipe
- `PUT /api/recipes/{id}` - Update a recipe
- `DELETE /api/recipes/{id}` - Delete a recipe
- `GET /api/recipes/search?q={query}` - Search recipes

#### Filtering Parameters
- `cuisine` - Filter by cuisine type
- `difficulty` - Filter by difficulty (easy, medium, hard)
- `cooking_time_min` - Minimum cooking time
- `cooking_time_max` - Maximum cooking time
- `include` - Comma-separated ingredients to include
- `exclude` - Comma-separated ingredients to exclude
- `tags` - Comma-separated tags to filter by

#### Metadata
- `GET /api/recipes/meta/cuisines` - Get all available cuisines
- `GET /api/recipes/meta/ingredients` - Get all available ingredients
- `GET /api/recipes/meta/count` - Get recipe count with filters

### Example API Usage

```bash
# Get all recipes
curl http://localhost:8000/api/recipes

# Filter by Italian cuisine
curl "http://localhost:8000/api/recipes?cuisine=Italian"

# Search for chocolate recipes
curl "http://localhost:8000/api/recipes/search?q=chocolate"

# Create a new recipe
curl -X POST http://localhost:8000/api/recipes \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Chocolate Chip Cookies",
    "ingredients": ["flour", "chocolate chips", "butter", "sugar"],
    "preparation": "Mix ingredients and bake for 12 minutes",
    "cooking_time": 15,
    "difficulty": "easy",
    "cuisine": "American"
  }'
```

## Testing

### Backend Tests
```bash
cd recipe
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Project Structure

```
recipe-finder/
├── recipe/                 # Backend FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models.py      # Pydantic models
│   │   ├── database.py    # Database configuration
│   │   ├── services.py    # Business logic
│   │   └── routes.py      # API routes
│   ├── tests/             # Backend tests
│   ├── main.py           # FastAPI application
│   ├── Dockerfile        # Backend Docker image
│   └── pyproject.toml    # Python dependencies
├── frontend/              # React frontend application
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API service layer
│   │   ├── types/         # TypeScript types
│   │   └── App.tsx        # Main App component
│   ├── public/           # Static assets
│   ├── Dockerfile        # Frontend Docker image
│   └── package.json      # Node.js dependencies
├── docker-compose.yml     # Multi-container setup
├── mongodb-init.js       # Database initialization
└── README.md             # This file
```

## Environment Variables

### Backend (.env)
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=recipe_finder
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
CORS_ORIGINS=http://localhost:3000,http://frontend:3000
LOG_LEVEL=INFO
```

### Frontend (.env)
```
REACT_APP_API_URL=http://localhost:8000
REACT_APP_KEYCLOAK_URL=http://localhost:8080
REACT_APP_KEYCLOAK_REALM=recipe-finder
REACT_APP_KEYCLOAK_CLIENT_ID=recipe-finder-client
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Authentication

The application now supports optional authentication through Keycloak:

- **Login/Logout**: Users can optionally log in through Keycloak
- **Token Management**: Automatic token refresh and API integration
- **Role-based Access**: Support for user roles (user, admin)
- **Optional Feature**: Application works without authentication

### Keycloak Setup

1. Start Keycloak with Docker Compose:
   ```bash
   docker-compose --profile keycloak up -d
   ```

2. Access Keycloak Admin Console: http://localhost:8080
   - Username: `admin`
   - Password: `admin123`

3. Follow the setup instructions in `keycloak-setup.md`

## Future Enhancements

- [x] User authentication and authorization (Keycloak integration)
- [ ] Recipe rating and reviews
- [ ] Recipe sharing and social features
- [ ] Meal planning functionality
- [ ] Shopping list generation
- [ ] Recipe import from URLs
- [ ] Advanced search with filters
- [ ] Recipe recommendations
- [ ] Mobile app (React Native)
- [ ] Recipe scaling calculator
- [ ] Nutritional information
- [ ] Recipe categories and collections
- [ ] Export recipes to PDF
- [ ] Recipe backup and restore
