// MongoDB initialization script for Recipe Finder
db = db.getSiblingDB('recipe_finder');

// Create collections
db.createCollection('recipes');

// Create indexes for better performance
db.recipes.createIndex({ "id": 1 }, { unique: true });
db.recipes.createIndex({ "cuisine": 1 });
db.recipes.createIndex({ "difficulty": 1 });
db.recipes.createIndex({ "cooking_time": 1 });
db.recipes.createIndex({ "ingredients": 1 });
db.recipes.createIndex({ "tags": 1 });
db.recipes.createIndex({ "created_at": -1 });

// Create text index for search functionality
db.recipes.createIndex({
  "title": "text",
  "ingredients": "text",
  "preparation": "text"
});

// Insert sample recipes
db.recipes.insertMany([
  {
    id: "550e8400-e29b-41d4-a716-446655440001",
    title: "Classic Spaghetti Carbonara",
    ingredients: [
      "Spaghetti",
      "Pancetta",
      "Eggs",
      "Pecorino Romano cheese",
      "Black pepper",
      "Salt"
    ],
    preparation: "1. Cook spaghetti in salted boiling water until al dente.\n2. Cut pancetta into small cubes and cook until crispy.\n3. Beat eggs with grated cheese and black pepper.\n4. Drain pasta, reserving some pasta water.\n5. Mix hot pasta with pancetta, then quickly stir in egg mixture.\n6. Add pasta water if needed for creaminess. Serve immediately.",
    cooking_time: 20,
    difficulty: "medium",
    cuisine: "Italian",
    servings: 4,
    tags: ["pasta", "quick", "traditional"],
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440002",
    title: "Chicken Tikka Masala",
    ingredients: [
      "Chicken breast",
      "Yogurt",
      "Onions",
      "Garlic",
      "Ginger",
      "Coconut milk",
      "Tomato paste",
      "Garam masala",
      "Turmeric",
      "Cumin",
      "Salt",
      "Oil"
    ],
    preparation: "1. Cut chicken into bite-sized pieces and marinate in yogurt with spices for 30 minutes.\n2. Cook chicken until golden brown and set aside.\n3. Sauté onions, garlic, and ginger until soft.\n4. Add spices and tomato paste, cook for 2 minutes.\n5. Add coconut milk and bring to simmer.\n6. Return chicken to pan and cook for 15 minutes. Serve with rice.",
    cooking_time: 45,
    difficulty: "medium",
    cuisine: "Indian",
    servings: 4,
    tags: ["curry", "spicy", "comfort food"],
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    id: "550e8400-e29b-41d4-a716-446655440003",
    title: "Simple Caesar Salad",
    ingredients: [
      "Romaine lettuce",
      "Parmesan cheese",
      "Bread",
      "Garlic",
      "Lemon",
      "Olive oil",
      "Dijon mustard",
      "Anchovy fillets",
      "Salt",
      "Black pepper"
    ],
    preparation: "1. Wash and chop lettuce into bite-sized pieces.\n2. Make croutons by toasting bread cubes with garlic and olive oil.\n3. Make dressing by whisking lemon juice, mustard, anchovies, and olive oil.\n4. Toss lettuce with dressing.\n5. Top with croutons and grated Parmesan.\n6. Season with salt and pepper.",
    cooking_time: 15,
    difficulty: "easy",
    cuisine: "American",
    servings: 4,
    tags: ["salad", "quick", "healthy"],
    created_at: new Date(),
    updated_at: new Date()
  }
]);

print("Recipe Finder database initialized successfully!");
print("Sample recipes inserted.");
