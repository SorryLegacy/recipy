import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Button,
  Input,
  Select,
  Space,
  Tag,
  Typography,
  Spin,
  Empty,
  message,
  Modal,
  Form,
  InputNumber,
} from 'antd';
import { SearchOutlined, EditOutlined, DeleteOutlined, EyeOutlined, PlusOutlined } from '@ant-design/icons';
import { Link } from 'react-router-dom';
import { Recipe, RecipeFilters } from '../types';
import { recipeService } from '../services/api';
import { useAuth } from '../hooks/useAuth';

const { Title, Text } = Typography;
const { Option } = Select;
const { TextArea } = Input;

const RecipeList: React.FC = () => {
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState<RecipeFilters>({});
  const [cuisines, setCuisines] = useState<string[]>([]);
  const [ingredients, setIngredients] = useState<string[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [showFilters, setShowFilters] = useState(false);
  const [deleteModalVisible, setDeleteModalVisible] = useState(false);
  const [recipeToDelete, setRecipeToDelete] = useState<string | null>(null);
  const { hasRole } = useAuth();

  useEffect(() => {
    loadRecipes();
    loadCuisines();
    loadIngredients();
  }, [filters]);

  // Debounced search effect
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      loadRecipes();
    }, 1000); // 1 seconds delay

    return () => clearTimeout(timeoutId);
  }, [searchTerm]);

  const loadRecipes = async () => {
    try {
      setLoading(true);
      const data = await recipeService.getRecipes(0, 100, filters, searchTerm);
      setRecipes(data);
    } catch (error) {
      message.error('Failed to load recipes');
    } finally {
      setLoading(false);
    }
  };

  const loadCuisines = async () => {
    try {
      const data = await recipeService.getCuisines();
      setCuisines(data);
    } catch (error) {
      console.error('Failed to load cuisines:', error);
    }
  };

  const loadIngredients = async () => {
    try {
      const data = await recipeService.getIngredients();
      setIngredients(data);
    } catch (error) {
      console.error('Failed to load ingredients:', error);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await recipeService.deleteRecipe(id);
      message.success('Recipe deleted successfully');
      loadRecipes();
    } catch (error) {
      message.error('Failed to delete recipe');
    }
    setDeleteModalVisible(false);
    setRecipeToDelete(null);
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'easy': return 'success';
      case 'medium': return 'warning';
      case 'hard': return 'error';
      default: return 'default';
    }
  };

  const clearFilters = () => {
    setFilters({});
    setSearchTerm('');
  };

  const renderFilters = () => (
    <Card title="Filters" className="recipe-filters">
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Select
            placeholder="Cuisine"
            allowClear
            style={{ width: '100%' }}
            value={filters.cuisine}
            onChange={(value) => setFilters({ ...filters, cuisine: value })}
          >
            {cuisines.map((cuisine) => (
              <Option key={cuisine} value={cuisine}>
                {cuisine}
              </Option>
            ))}
          </Select>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Select
            placeholder="Difficulty"
            allowClear
            style={{ width: '100%' }}
            value={filters.difficulty}
            onChange={(value) => setFilters({ ...filters, difficulty: value })}
          >
            <Option value="easy">Easy</Option>
            <Option value="medium">Medium</Option>
            <Option value="hard">Hard</Option>
          </Select>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <InputNumber
            placeholder="Min cooking time"
            style={{ width: '100%' }}
            value={filters.cooking_time_min}
            onChange={(value) => setFilters({ ...filters, cooking_time_min: value || undefined })}
            min={1}
          />
        </Col>
        <Col xs={24} sm={12} md={6}>
          <InputNumber
            placeholder="Max cooking time"
            style={{ width: '100%' }}
            value={filters.cooking_time_max}
            onChange={(value) => setFilters({ ...filters, cooking_time_max: value || undefined })}
            min={1}
          />
        </Col>
      </Row>
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} sm={12} md={12}>
          <Select
            mode="tags"
            placeholder="Include ingredients (recipes must contain ALL)"
            allowClear
            style={{ width: '100%' }}
            value={filters.include_ingredients}
            onChange={(value) => setFilters({ ...filters, include_ingredients: value })}
            options={ingredients.map(ingredient => ({ label: ingredient, value: ingredient }))}
            tokenSeparators={[',']}
          />
        </Col>
        <Col xs={24} sm={12} md={12}>
          <Select
            mode="tags"
            placeholder="Exclude ingredients (recipes must NOT contain ANY)"
            allowClear
            style={{ width: '100%' }}
            value={filters.exclude_ingredients}
            onChange={(value) => setFilters({ ...filters, exclude_ingredients: value })}
            options={ingredients.map(ingredient => ({ label: ingredient, value: ingredient }))}
            tokenSeparators={[',']}
          />
        </Col>
      </Row>
      <Row style={{ marginTop: 16 }}>
        <Col span={24}>
          <Space>
            <Button onClick={clearFilters}>Clear Filters</Button>
            <Button type="primary" onClick={() => setShowFilters(!showFilters)}>
              {showFilters ? 'Hide' : 'Show'} Advanced Filters
            </Button>
          </Space>
        </Col>
      </Row>
    </Card>
  );

  return (
    <div>
      <Row justify="space-between" align="middle" style={{ marginBottom: 24 }}>
        <Col>
          <Title level={2}>Recipe Collection</Title>
        </Col>
        <Col>
          <Link to="/recipes/new">
            <Button type="primary" icon={<PlusOutlined />}>
              Add New Recipe
            </Button>
          </Link>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={16}>
          <Input
            placeholder="Search recipes... (auto-search after 1s)"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            size="large"
            prefix={<SearchOutlined />}
          />
        </Col>
        <Col xs={24} sm={8}>
          <Button onClick={() => setShowFilters(!showFilters)} style={{ width: '100%' }}>
            {showFilters ? 'Hide' : 'Show'} Filters
          </Button>
        </Col>
      </Row>

      {showFilters && renderFilters()}

      <Spin spinning={loading}>
        {recipes.length === 0 ? (
          <Empty description="No recipes found" />
        ) : (
          <Row gutter={[16, 16]}>
            {recipes.map((recipe) => (
              <Col xs={24} sm={12} md={8} lg={6} key={recipe.id}>
                <Card
                  hoverable
                  className="recipe-card"
                  actions={[
                    <Link to={`/recipes/${recipe.id}`}>
                      <EyeOutlined key="view" />
                    </Link>,
                    <Link to={`/recipes/${recipe.id}/edit`}>
                      <EditOutlined key="edit" />
                    </Link>,
                    ...(hasRole('admin') ? [
                      <DeleteOutlined
                        key="delete"
                        onClick={() => {
                          setRecipeToDelete(recipe.id);
                          setDeleteModalVisible(true);
                        }}
                      />
                    ] : []),
                  ]}
                >
                  <Card.Meta
                    title={recipe.title}
                    description={
                      <div>
                        <Text type="secondary">{recipe.cuisine}</Text>
                        <br />
                        <Tag color={getDifficultyColor(recipe.difficulty)}>
                          {recipe.difficulty.toUpperCase()}
                        </Tag>
                        <Tag>{recipe.cooking_time} min</Tag>
                        <br />
                        <Text ellipsis>
                          {recipe.preparation}
                        </Text>
                      </div>
                    }
                  />
                </Card>
              </Col>
            ))}
          </Row>
        )}
      </Spin>

      <Modal
        title="Delete Recipe"
        open={deleteModalVisible}
        onOk={() => recipeToDelete && handleDelete(recipeToDelete)}
        onCancel={() => {
          setDeleteModalVisible(false);
          setRecipeToDelete(null);
        }}
        okText="Delete"
        cancelText="Cancel"
        okButtonProps={{ danger: true }}
      >
        <p>Are you sure you want to delete this recipe? This action cannot be undone.</p>
      </Modal>
    </div>
  );
};

export default RecipeList;
